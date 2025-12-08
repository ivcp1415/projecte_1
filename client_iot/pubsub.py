# Copyright Amazon.com, Inc. or its affiliates. All Rights Reserved.
# SPDX-License-Identifier: Apache-2.0.

from awsiot import mqtt5_client_builder
from awscrt import mqtt5
import threading
import time
import uuid
import json
import config
from API.Models.NFCData import NFCData
from fastapi import Depends
from db import get_session
from API.services.Registre_service import create_registre_from_NFC


class IoTClient:
    def __init__(self, registre_service=None):
        self.client = None
        self.registre_service = registre_service
        self.connection_success_event = threading.Event()
        self.stopped_event = threading.Event()
        self.received_count = 0
        self.client_id = f"fastapi-iot-{uuid.uuid4().hex[:8]}"

        # Configuració
        self.TIMEOUT = 10000        self.message_topic = "nfc/tags"

    # Callback quan es rep un missatge
    def on_publish_received(self, publish_packet_data):
        publish_packet = publish_packet_data.publish_packet
        message = publish_packet.payload.decode('utf-8')
        print(f"==== Received message from topic '{publish_packet.topic}': {message} ====\n")

        # Processar amb el servei de registre si està disponible
        if self.registre_service:
            try:
                nfc_data = json.loads(message)
                print(nfc_data)

                # create tag object
                tag = NFCData(
                    tag_id = nfc_data.get("tagId"),
                    timestamp = nfc_data.get("timestamp")
                )

                # get db_session
                db = get_session()
                registre_entry = create_registre_from_NFC(tag, db)
                if registre_entry:
                    print(f"✅ Registre {registre_entry} per alumne {registre_entry.id_usuari} creat automàticament")
                else:
                    print("❌ Error creant el registre")
            except json.JSONDecodeError:
                print("❌ Missatge no és JSON vàlid")
            except Exception as e:
                print(f"❌ Error processant missatge: {e}")

        # Track number of publishes received
        self.received_count += 1

    # Callback for the lifecycle event Stopped
    def on_lifecycle_stopped(self, lifecycle_stopped_data: mqtt5.LifecycleStoppedData):
        print("Lifecycle Stopped\n")
        self.stopped_event.set()

    # Callback for lifecycle event Attempting Connect
    def on_lifecycle_attempting_connect(self, lifecycle_attempting_connect_data: mqtt5.LifecycleAttemptingConnectData):
        print(
            f"Lifecycle Connection Attempt\nConnecting to endpoint: '{config.AWS_IOT_ENDPOINT}' with client_iot ID '{self.client_id}'")

    # Callback for the lifecycle event Connection Success
    def on_lifecycle_connection_success(self, lifecycle_connect_success_data: mqtt5.LifecycleConnectSuccessData):
        connack_packet = lifecycle_connect_success_data.connack_packet
        print("Lifecycle Connection Success with reason code:{}\n".format(
            repr(connack_packet.reason_code)))
        self.connection_success_event.set()

    # Callback for the lifecycle event Connection Failure
    def on_lifecycle_connection_failure(self, lifecycle_connection_failure: mqtt5.LifecycleConnectFailureData):
        print("Lifecycle Connection Failure with exception:{}".format(
            lifecycle_connection_failure.exception))

    # Callback for the lifecycle event Disconnection
    def on_lifecycle_disconnection(self, lifecycle_disconnect_data: mqtt5.LifecycleDisconnectData):
        print("Lifecycle Disconnected with reason code:{}".format(
            lifecycle_disconnect_data.disconnect_packet.reason_code if lifecycle_disconnect_data.disconnect_packet else "None"))

    def connect(self):
        """Connect to AWS IoT Core"""
        print("\nStarting MQTT5 Client for FastAPI\n")

        # Validate that required configuration is present
        if not all([config.AWS_IOT_ENDPOINT, config.AWS_CERT_CRT, config.AWS_CERT_PRIVATE]):
            raise ValueError("Missing required AWS IoT configuration. Please check your environment variables.")

        print(f"Using endpoint: {config.AWS_IOT_ENDPOINT}")
        print(f"Using certificate: {config.AWS_CERT_CRT}")
        print(f"Using private key: {config.AWS_CERT_PRIVATE}")
        if config.AWS_CERT_CA:
            print(f"Using CA file: {config.AWS_CERT_CA}")

        # Create MQTT5 client_iot
        print("==== Creating MQTT5 Client ====\n")
        self.client = mqtt5_client_builder.mtls_from_path(
            endpoint=config.AWS_IOT_ENDPOINT,
            cert_filepath=config.AWS_CERT_CRT,
            pri_key_filepath=config.AWS_CERT_PRIVATE,
            on_publish_received=self.on_publish_received,
            on_lifecycle_stopped=self.on_lifecycle_stopped,
            on_lifecycle_attempting_connect=self.on_lifecycle_attempting_connect,
            on_lifecycle_connection_success=self.on_lifecycle_connection_success,
            on_lifecycle_connection_failure=self.on_lifecycle_connection_failure,
            on_lifecycle_disconnection=self.on_lifecycle_disconnection,
            client_id=self.client_id,
            ca_filepath=config.AWS_CERT_CA)

        # Start the client_iot
        print("==== Starting client_iot ====")
        self.client.start()

        # Wait for connection
        if not self.connection_success_event.wait(self.TIMEOUT):
            raise TimeoutError("Connection timeout")

        # Subscribe to NFC topic
        print(f"==== Subscribing to topic '{self.message_topic}' ====")
        subscribe_future = self.client.subscribe(subscribe_packet=mqtt5.SubscribePacket(
            subscriptions=[mqtt5.Subscription(
                topic_filter=self.message_topic,
                qos=mqtt5.QoS.AT_LEAST_ONCE)]
        ))
        suback = subscribe_future.result(self.TIMEOUT)
        print("Suback received with reason code:{}\n".format(suback.reason_codes))

    def disconnect(self):
        """Disconnect from AWS IoT Core"""
        if self.client:
            print("==== Stopping Client ====")
            self.client.stop()

            if not self.stopped_event.wait(self.TIMEOUT):
                raise TimeoutError("Stop timeout")

            print("==== Client Stopped! ====")

    def publish_message(self, topic: str, message: str):
        """Publish a message to AWS IoT"""
        publish_future = self.client.publish(mqtt5.PublishPacket(
            topic=topic,
            payload=message,
            qos=mqtt5.QoS.AT_LEAST_ONCE
        ))
        publish_completion_data = publish_future.result(self.TIMEOUT)
        print("PubAck received with {}\n".format(repr(publish_completion_data.puback.reason_code)))
        return publish_completion_data


# Funció per crear el client_iot (per usar amb FastAPI)
def create_iot_client(registre_service=None):
    return IoTClient(registre_service)


# Codi original per executar standalone (opcional)
if __name__ == '__main__':
    # Aquest codi només s'executa si s'executa pubsub.py directament
    client = IoTClient()

    try:
        client.connect()

        # Mantenir el client_iot connectat
        print("🚀 Client connectat. Prem Ctrl+C per sortir.")
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\n🛑 Aturant client_iot...")
    finally:
        client.disconnect()