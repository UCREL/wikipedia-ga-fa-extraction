#!/bin/bash

usage() {
    echo "Usage: $0 <LANGUAGE_FILE> <OUTPUT_DIR> <WIKIPEDIA_DUMP_DATE> <OVERWRITE>"
    echo "This script downloads all of the required meta data to the <OUTPUT_DIR> for each language in the <LANGUAGE_FILE> "
    echo "to <OUTPUT_DIR> within the folder <OUTPUT_DIR>/LANGUAGE_CODE i.e. <OUTPUT_DIR>/en. "
    echo "The meta data per language download will be 3 SQL tables from the <WIKIPEDIA_DUMP_DATE> timestamp dump: "
    echo "* Category Links SQL table: https://www.mediawiki.org/wiki/Manual:Categorylinks_table"
    echo "* Link Target SQL table: ttps://www.mediawiki.org/wiki/Manual:Linktarget_table"
    echo "* Page SQL table: https://www.mediawiki.org/wiki/Manual:Page_table"
    echo "IF <OVERWRITE> is set to 0 it will not overwrite any of the downloaded data "
    echo "if it is set to 1 it will overwrite any of the downloaded data."
    echo ""
    exit 1
}

if [ "$#" -ne 4 ]; then
    echo "Error: Invalid number of arguments should be 4 got $# ."
    echo "The 4 should be <LANGUAGE_FILE> <OUTPUT_DIR> <WIKIPEDIA_DUMP_DATE> <OVERWRITE>"
    usage
fi

SCRIPT_DIR=$(dirname "$0")
LANGUAGE_FILE=$1

if [ ! -f "${LANGUAGE_FILE}" ]; then
    echo "The YAML formatted language file most exist, this does not: ${LANGUAGE_FILE}"
    exit 1
fi
echo "Language file: ${LANGUAGE_FILE}"

OUTPUT_DIR=$2

WIKIPEDIA_DUMP_DATE=$3
echo "Wikipedia Dump Date: ${WIKIPEDIA_DUMP_DATE}"

OVERWRITE=$4
if [ "$OVERWRITE" -ne 0 ] && [ "$OVERWRITE" -ne 1 ]; then
    echo "Error: <OVERWRITE> must be 0 or 1 not ${OVERWRITE}"
    usage
fi


wikipedia_language_names_array=$(yq eval '.languages[] | .language' ${LANGUAGE_FILE})
IFS=$'\n' read -ra wikipedia_language_names_array -d '' <<< "$wikipedia_language_names_array"
wikipedia_language_codes_array=$(yq eval '.languages[] | .wikipedia_code' ${LANGUAGE_FILE})

echo "Downloading the meta data for the following "${#wikipedia_language_names_array[@]}" languages: "${wikipedia_language_names_array[@]}""
echo ""

for wikipedia_language_code in ${wikipedia_language_codes_array}
do
    echo "---------------------------------------------------"
    echo "Downloading meta data for ${wikipedia_language_code}"
    bash ${SCRIPT_DIR}/download_meta_data.sh ${wikipedia_language_code} ${WIKIPEDIA_DUMP_DATE} ${OUTPUT_DIR}/${wikipedia_language_code} ${OVERWRITE}
    if [ $? -ne 0 ]; then
        echo "Error downloading meta data for ${wikipedia_language_code}"
        exit 1
    fi
    echo "Finished downloading meta data for ${wikipedia_language_code}"
    echo "---------------------------------------------------"
    echo ""
done