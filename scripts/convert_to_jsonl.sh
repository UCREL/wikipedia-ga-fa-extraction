#!/bin/bash

usage() {
    echo "Usage: $0 <LANGUAGE_CODE> <LANGUAGE_FILE> <MARIADB_PORT> <MARIADB_ENV_FILE> <DATA_DIR> <OUTPUT_FILE> "
    echo "This script for the given <LANGUAGE_CODE> will start up a MariaDB docker container hosted on port "
    echo "<MARIADB_PORT> using the MARIADB_ROOT_PASSWORD and MARIADB_DATABASE environment variables saved in "
    echo "<MARIADB_ENV_FILE>. The <DATA_DIR> should point to the directory that contains the language specific "
    echo "SQL tables whereby each SQL table file name should start with the given <LANGUAGE_CODE> in gziped compressed format. "
    echo "The SQL tables will be loaded in the MariaDB database and then the 'wikipedia_ga_fa_data_extraction.py' script "
    echo "will extract out the Wikipedia article IDs in JSONL format for Good and Featured articles to the "
    echo "given <OUTPUT_FILE>. The <LANGUAGE_FILE> is used to find the relevant Featured and Good article category names "
    echo "for the given <LANGUAGE_CODE>"
    echo ""
    exit 1
}

if [ "$#" -ne 6 ]; then
    echo "Error: Invalid number of arguments should be 6 got $# ."
    echo "The 6 should be <LANGUAGE_CODE> <LANGUAGE_FILE> <MARIADB_PORT> <MARIADB_ENV_FILE> <DATA_DIR> <OUTPUT_FILE>"
    usage
fi

SCRIPT_DIR=$(dirname "$0")
LANGUAGE_CODE=$1
LANGUAGE_FILE=$2
MARIADB_PORT=$3
MARIADB_ENV_FILE=$4
DATA_DIR=$5
OUTPUT_FILE=$6

DOCKER_CONTAINER_NAME="wikipedia-data-${LANGUAGE_CODE}"

docker run \
--name ${DOCKER_CONTAINER_NAME} \
--env-file ${MARIADB_ENV_FILE} \
-d \
-p 127.0.0.1:${MARIADB_PORT}:3306 \
mariadb:11.8.6-noble \
--innodb-io-capacity=30000 \
--innodb-doublewrite=OFF \
--innodb-buffer-pool-size=8G \
--innodb-log-file-size=1G \
--innodb-log-buffer-size=32M \
--innodb-flush-log-at-trx-commit=2 

sleep 10 # TODO change this to wait for the port to be "alive"

source ${MARIADB_ENV_FILE} && gunzip -c ${DATA_DIR}/${LANGUAGE_CODE}* \
  | docker exec -i ${DOCKER_CONTAINER_NAME} mariadb -u root --password=${MARIADB_ROOT_PASSWORD} --database=${MARIADB_DATABASE}

uv run ${SCRIPT_DIR}/wikipedia_ga_fa_data_extraction.py ${MARIADB_ENV_FILE} ${MARIADB_PORT} ${OUTPUT_FILE} ${LANGUAGE_FILE} ${LANGUAGE_CODE}

docker rm -f ${DOCKER_CONTAINER_NAME}

echo "All data should now be in JSONL format at ${OUTPUT_FILE}"