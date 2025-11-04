# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0.

from awsiot import mqtt5_client_builder
from awscrt import mqtt5
import threading
import time
import uuid
from config import config  # Import your config

# Remove the argument parsing section entirely and replace with config usage

TIMEOUT = 10000
# Set default values that can be overridden if needed
message_count = 5
message_topic = "nfc/tags"
message_string = "Hello from mqtt5 sample"
# Events used within callbacks to progress sample
connection_success_event = threading.Event()
stopped_event = threading.Event()
received_all_event = threading.Event()
received_count = 0


# Callback when any publish is received
def on_publish_received(publish_packet_data):
    publish_packet = publish_packet_data.publish_packet
    print("==== Received message from topic '{}': {} ====\n".format(
        publish_packet.topic, publish_packet.payload.decode('utf-8')))

    # Track number of publishes received
    global received_count
    received_count += 1
    if received_count == message_count:
        received_all_event.set()


# Callback for the lifecycle event Stopped
def on_lifecycle_stopped(lifecycle_stopped_data: mqtt5.LifecycleStoppedData):
    print("Lifecycle Stopped\n")
    stopped_event.set()


# Callback for lifecycle event Attempting Connect
def on_lifecycle_attempting_connect(lifecycle_attempting_connect_data: mqtt5.LifecycleAttemptingConnectData):
    print("Lifecycle Connection Attempt\nConnecting to endpoint: '{}' with client ID'{}'".format(
        config.AWS_IOT_ENDPOINT, client_id))


# Callback for the lifecycle event Connection Success
def on_lifecycle_connection_success(lifecycle_connect_success_data: mqtt5.LifecycleConnectSuccessData):
    connack_packet = lifecycle_connect_success_data.connack_packet
    print("Lifecycle Connection Success with reason code:{}\n".format(
        repr(connack_packet.reason_code)))
    connection_success_event.set()


# Callback for the lifecycle event Connection Failure
def on_lifecycle_connection_failure(lifecycle_connection_failure: mqtt5.LifecycleConnectFailureData):
    print("Lifecycle Connection Failure with exception:{}".format(
        lifecycle_connection_failure.exception))


# Callback for the lifecycle event Disconnection
def on_lifecycle_disconnection(lifecycle_disconnect_data: mqtt5.LifecycleDisconnectData):
    print("Lifecycle Disconnected with reason code:{}".format(
        lifecycle_disconnect_data.disconnect_packet.reason_code if lifecycle_disconnect_data.disconnect_packet else "None"))


if __name__ == '__main__':
    print("\nStarting MQTT5 X509 PubSub Sample\n")

    # Generate a client ID
    client_id = f"mqtt5-sample-{uuid.uuid4().hex[:8]}"

    # Validate that required configuration is present
    if not all([config.AWS_IOT_ENDPOINT, config.AWS_CERT_CRT, config.AWS_CERT_PRIVATE]):
        raise ValueError("Missing required AWS IoT configuration. Please check your environment variables.")

    print(f"Using endpoint: {config.AWS_IOT_ENDPOINT}")
    print(f"Using certificate: {config.AWS_CERT_CRT}")
    print(f"Using private key: {config.AWS_CERT_PRIVATE}")
    if config.AWS_CERT_CA:
        print(f"Using CA file: {config.AWS_CERT_CA}")

    # Create MQTT5 client using mutual TLS via X509 Certificate and Private Key
    print("==== Creating MQTT5 Client ====\n")
    client = mqtt5_client_builder.mtls_from_path(
        endpoint=config.AWS_IOT_ENDPOINT,
        cert_filepath=config.AWS_CERT_CRT,
        pri_key_filepath=config.AWS_CERT_PRIVATE,
        on_publish_received=on_publish_received,
        on_lifecycle_stopped=on_lifecycle_stopped,
        on_lifecycle_attempting_connect=on_lifecycle_attempting_connect,
        on_lifecycle_connection_success=on_lifecycle_connection_success,
        on_lifecycle_connection_failure=on_lifecycle_connection_failure,
        on_lifecycle_disconnection=on_lifecycle_disconnection,
        client_id=client_id,
        ca_filepath=config.AWS_CERT_CA)

    # Start the client, instructing the client to desire a connected state. The client will try to
    # establish a connection with the provided settings. If the client is disconnected while in this
    # state it will attempt to reconnect automatically.
    print("==== Starting client ====")
    client.start()

    # We await the `on_lifecycle_connection_success` callback to be invoked.
    if not connection_success_event.wait(TIMEOUT):
        raise TimeoutError("Connection timeout")

    # Subscribe
    print("==== Subscribing to topic '{}' ====".format(message_topic))
    subscribe_future = client.subscribe(subscribe_packet=mqtt5.SubscribePacket(
        subscriptions=[mqtt5.Subscription(
            topic_filter=message_topic,
            qos=mqtt5.QoS.AT_LEAST_ONCE)]
    ))
    suback = subscribe_future.result(TIMEOUT)
    print("Suback received with reason code:{}\n".format(suback.reason_codes))

    # Publish
    if message_count == 0:
        print("==== Sending messages until program killed ====\n")
    else:
        print("==== Sending {} message(s) ====\n".format(message_count))

    publish_count = 1
    while (publish_count <= message_count) or (message_count == 0):
        message = f"{message_string} [{publish_count}]"
        print(f"Publishing message to topic '{message_topic}': {message}")
        publish_future = client.publish(mqtt5.PublishPacket(
            topic=message_topic,
            payload=message,
            qos=mqtt5.QoS.AT_LEAST_ONCE
        ))
        publish_completion_data = publish_future.result(TIMEOUT)
        print("PubAck received with {}\n".format(repr(publish_completion_data.puback.reason_code)))
        time.sleep(1.5)
        publish_count += 1

    received_all_event.wait(TIMEOUT)
    print("{} message(s) received.\n".format(received_count))

    # Unsubscribe
    print("==== Unsubscribing from topic '{}' ====".format(message_topic))
    unsubscribe_future = client.unsubscribe(unsubscribe_packet=mqtt5.UnsubscribePacket(
        topic_filters=[message_topic]))
    unsuback = unsubscribe_future.result(TIMEOUT)
    print("Unsubscribed with {}\n".format(unsuback.reason_codes))

    # Stop the client. Instructs the client to disconnect and remain in a disconnected state.
    print("==== Stopping Client ====")
    client.stop()

    if not stopped_event.wait(TIMEOUT):
        raise TimeoutError("Stop timeout")

    print("==== Client Stopped! ====")