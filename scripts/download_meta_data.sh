#!/bin/bash

usage() {
    echo "Usage: $0 <LANGUAGE> <WIKIPEDIA_DUMP_DATE> <OUTPUT_DIR> <OVERWRITE>"
    echo "This script downloads all of the required meta data to the <OUTPUT_DIR> for each <LANGUAGE> "
    echo "and each language should have a separate <OUTPUT_DIR>. "
    echo "The meta data download will be 3 SQL tables from the <WIKIPEDIA_DUMP_DATE> timestamp dump: "
    echo "* Category Links SQL table: https://www.mediawiki.org/wiki/Manual:Categorylinks_table"
    echo "* Link Target SQL table: ttps://www.mediawiki.org/wiki/Manual:Linktarget_table"
    echo "* Page SQL table: https://www.mediawiki.org/wiki/Manual:Page_table"
    echo "IF <OVERWRITE> is set to 0 it will not overwrite any of the downloaded data "
    echo "if it is set to 1 it will overwrite any of the downloaded data."
    echo "TO NOTE the <LANGUAGE> should be the two letter language code of which these "
    echo "are normally ISO 639 codes: https://en.wikipedia.org/wiki/List_of_ISO_639_language_codes"
    echo ""
    exit 1
}



if [ "$#" -ne 4 ]; then
    echo "Error: Invalid number of arguments should be 4 got $# ."
    echo "The 4 should be <LANGUAGE> <WIKIPEDIA_DUMP_DATE> <OUTPUT_DIR> <OVERWRITE>"
    usage
fi

SCRIPT_DIR=$(dirname "$0")

LANGUAGE=$1
echo "Language: ${LANGUAGE}"

WIKIPEDIA_DUMP_DATE=$2
echo "Wikipedia Dump Date: ${WIKIPEDIA_DUMP_DATE}"

OUTPUT_DIR=$3
if [ ! -d "$OUTPUT_DIR" ]; then
    echo "Creating output directory: ${OUTPUT_DIR}"
    mkdir -p "$OUTPUT_DIR"
fi

OVERWRITE=$4
if [ "$OVERWRITE" -ne 0 ] && [ "$OVERWRITE" -ne 1 ]; then
    echo "Error: <OVERWRITE> must be 0 or 1 not ${OVERWRITE}"
    usage
fi

echo "Saving $LANGUAGE Wikipedia SQL tables to: ${OUTPUT_DIR}"

if [ $OVERWRITE -eq 1 ]; then
    echo "Overwriting any existing data in ${OUTPUT_DIR}"
fi

wikipedia_sql_tables=(
    "categorylinks"
    "linktarget"
    "page"
)

echo "Processing the following Wikipedia SQL tables per Language: ${wikipedia_sql_tables[@]}"

for wikipedia_sql_table in "${wikipedia_sql_tables[@]}"; do
    if [ "$OVERWRITE" -eq 0 ] && [ -f "${OUTPUT_DIR}/${LANGUAGE}-${wikipedia_sql_table}.sql.gz" ]; then
        echo "Skipping ${LANGUAGE}wiki ${wikipedia_sql_table} SQL table as it already exists."
        continue
    fi

    echo "Downloading ${LANGUAGE}wiki ${wikipedia_sql_table} SQL table"
    download_url="https://dumps.wikimedia.org/${LANGUAGE}wiki/${WIKIPEDIA_DUMP_DATE}/${LANGUAGE}wiki-${WIKIPEDIA_DUMP_DATE}-${wikipedia_sql_table}.sql.gz"
    wget --method=HEAD -O- ${download_url}
    if [ $? -ne 0 ]; then
        echo "Failed to download ${LANGUAGE}wiki ${wikipedia_sql_table} SQL table."
        echo "This could be due to the <WIKIPEDIA_DUMP_DATE> being too old."
        echo "Please check the date you have provided."
        echo "It could also be because the ${LANGUAGE} is not supported or it is not"
        echo "a valid Wikipedia language code. Most Wikipedia language codes are 2 letter "
        echo "ISO 639 codes: https://en.wikipedia.org/wiki/List_of_ISO_639_language_codes "
        echo "EXITING..."
        exit 1
    fi
    echo "Downloading ${LANGUAGE}wiki ${wikipedia_sql_table} SQL table. to ${OUTPUT_DIR}/${LANGUAGE}-${wikipedia_sql_table}.sql.gz"
    wget -O- ${download_url} \
    > ${OUTPUT_DIR}/${LANGUAGE}-${wikipedia_sql_table}.sql.gz
    echo "Finished downloading ${LANGUAGE}wiki ${wikipedia_sql_table} SQL table."
done