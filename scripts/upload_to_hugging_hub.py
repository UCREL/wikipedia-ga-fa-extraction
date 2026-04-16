from pathlib import Path
from typing import Annotated

import typer
from huggingface_hub.repocard import RepoCard
from huggingface_hub import DatasetCardData
from huggingface_hub import upload_folder
from huggingface_hub import create_branch
from huggingface_hub import list_repo_refs

import language_stats_table

def get_number_lines(a_file: Path) -> int:
    count = 0
    with a_file.open("r") as f:
        for line in f:
            count += 1
    return count

def get_size_category(total_number_samples: int) -> list[str]:
    if total_number_samples < 1000:
        return ["n<1K"]
    elif total_number_samples < 10000:
        return ["1K<n<10K"]
    elif total_number_samples < 100000:
        return ["10K<n<100K"]
    elif total_number_samples < 1000000:
        return ["100K<n<1M"]
    else:
        raise ValueError("Number of samples is too large please adjust "
                         f"the code to handle this: {total_number_samples}")



def main(dataset_template_path: Annotated[Path, typer.Argument(help="The file path to the dataset README template.")],
         dataset_folder: Annotated[Path, typer.Argument(help="Directory that contains all of the JSONL data files to upload")],
         languages_yaml_file: Annotated[Path, typer.Argument(help="The file path to the languages.yaml file.")],
         wikipedia_timestamp: Annotated[str, typer.Argument(help="The timestamp of the Wikipedia data dump in the following format (YYYY-MM-DD), i.e. 2025-12-01")],
         revision: Annotated[str, typer.Argument(help="The revision/tag to push the dataset too, i.e. main")],
         repo_id: Annotated[str, typer.Argument(help="The Hugging Face repo id to push the dataset too, i.e. ucrelnlp/wikipedia-ga-fa-ids")]) -> None:
    
    if not dataset_folder.exists():
        raise FileNotFoundError(f"{dataset_folder} does not exist")

    if not dataset_template_path.exists():
        raise FileNotFoundError(f"{dataset_template_path} does not exist")

    code_to_language = language_stats_table.build_code_to_language(languages_yaml_file)
    dataset_files_to_upload: list[Path] = []
    dataset_language_codes: list[str] = []
    language_configs = []
    dataset_table_rows: list[tuple[str, str, int, int, int]] = []
    dataset_size = 0
    typer.echo("The following files will be uploaded:")
    for file in dataset_folder.iterdir():
        if file.suffix == ".jsonl":
            typer.echo(f"{file}")
            dataset_files_to_upload.append(file)
            dataset_language_code = file.stem
            dataset_language_codes.append(dataset_language_code)
            dataset_size += get_number_lines(file)
            language_config = {
                "config_name": dataset_language_code,
                "data_files":
                [
                    {
                        "split": "train",
                        "path": f"data/{dataset_language_code}.jsonl"
                    }
                ]
            }
            language_configs.append(language_config)
            language = code_to_language.get(dataset_language_code, None)
            if language is None:
                raise ValueError(f"Unknown language code: {dataset_language_code}")
            total, ga, fa = language_stats_table.count_articles(file)
            dataset_table_rows.append((language, dataset_language_code, total, ga, fa))

    dataset_table = language_stats_table.generate_table(dataset_table_rows)
    if not dataset_files_to_upload:
        raise FileNotFoundError(f"Found no .jsonl files in {dataset_folder}")

    
    
    
    licenses = ["cc-by-sa-4.0", "gfdl"]
    title = "Wikipedia Good and Featured Articles"
    multilinguality="multilingual"

    dataset_card_data = DatasetCardData(
        license=licenses,
        pretty_name=title,
        multilinguality=multilinguality,
        language=dataset_language_codes,
        size_categories=get_size_category(dataset_size),
        configs=language_configs,
        viewer=True
    )

    if revision != "main":
        for branch in list_repo_refs(repo_id, repo_type="dataset").branches:
            if branch.name == revision:
                break
        else:
            create_branch(repo_id, branch=revision, exist_ok=False, repo_type="dataset")

    repo_card: RepoCard = RepoCard.from_template(
        dataset_card_data,
        template_path=str(str(dataset_template_path)),
        template_str=None,
        title=title,
        number_languages=len(dataset_language_codes),
        wikipedia_timestamp=wikipedia_timestamp,
        dataset_table=dataset_table
    )
    repo_card.push_to_hub(
        repo_id,
        repo_type="dataset",
        revision=revision
    )

    upload_commit = upload_folder(
        repo_id=repo_id,
        revision=revision,
        folder_path=dataset_folder,
        path_in_repo="data",
        allow_patterns=["*.jsonl"],
        repo_type="dataset",
        run_as_future=False
    )



if __name__ == "__main__":
    typer.run(main)