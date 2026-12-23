#!/usr/bin/env bash
set -euo pipefail
BOOTSTRAP_SERVER="${KAFKA_BOOTSTRAP_SERVERS:-kafka:9092}"
until /opt/kafka/bin/kafka-topics.sh --bootstrap-server "${BOOTSTRAP_SERVER}" --list >/dev/null 2>&1; do
  sleep 2
done
for topic in "investigation.requested" "investigation.completed" "investigation.failed" "investigation.dlq"; do
  /opt/kafka/bin/kafka-topics.sh --bootstrap-server "${BOOTSTRAP_SERVER}" --create --if-not-exists --topic "${topic}" --partitions 1 --replication-factor 1
done
echo "All MysteryAI Kafka topics are ready."
