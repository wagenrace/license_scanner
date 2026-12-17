from pathlib import Path
from typing import List
import requests
from license_scanner.parse_license import parse_license
from license_scanner.parse_license.licenses_synonyms import LICENSES_SYNONYMS
import re

license_url = "https://raw.githubusercontent.com/spdx/license-list-data/refs/heads/main/json/licenses.json"


def get_spdx_licenses() -> List[List[str]]:
    """
    Get all SPDX licenses from the SPDX website.
    """
    # Get the JSON content of the page
    response = requests.get(license_url)
    json_content = response.json()

    _licenses = []
    for license in json_content["licenses"]:
        license_name = license["name"]
        license_id = license["licenseId"]
        license_parsed = parse_license(license_name)
        license_id_parsed = parse_license(license_id)
        if (
            LICENSES_SYNONYMS.get(license_parsed.lower()) is None
            or LICENSES_SYNONYMS.get(license_id_parsed.lower()) is None
        ):
            _licenses.append([license_name, license_id])
    return _licenses


def create_variable_name(license_id: str) -> str:
    """
    Create a variable name from the license ID.
    """
    variable_name = license_id.lower().replace("-", "_").replace(".", "_")
    if variable_name[0].isdigit():
        variable_name = "_" + variable_name
    return variable_name


licenses = get_spdx_licenses()

if len(licenses) == 0:
    print("All licenses found in license_scanner")
else:
    print(f"{len(licenses)} licenses not found in license_scanner")

    # Print for readme
    print("\nREADME\n")

    all_licenses = list(set(LICENSES_SYNONYMS.values()))
    for _license in licenses:
        print(f"- {_license[0]}")
        all_licenses.append(_license[0])

    # Sort but based on lower case
    all_licenses = sorted(all_licenses, key=lambda x: x.lower())

    readme_path = Path(__file__).parents[1] / "README.md"
    readme_full_text = readme_path.read_text()
    new_readme_licenses = (
        "\n## Supported licenses\n\n- " + "\n- ".join(all_licenses) + "\n\n#"
    )
    new_readme_text = re.sub(
        r"\n## Supported licenses\n\n((.*\n)*)\n#",
        new_readme_licenses,
        readme_full_text,
    )

    readme_path.write_text(new_readme_text)

    # Print new variables
    python_path = (
        Path(__file__).parents[1]
        / "src"
        / "license_scanner"
        / "parse_license"
        / "licenses_synonyms.py"
    )

    # New variable names
    start_string = "# start: all licenses variables"
    stop_string = "# stop: all licenses variables"
    python_full_text = python_path.read_text()
    all_license_variables = re.findall(
        rf"{start_string}\n((.*\n)*){stop_string}",
        python_full_text,
    )[0][0].split("\n")

    print("\nVariables\n")
    for _license in licenses:
        variable_name = create_variable_name(_license[1])
        new_line = f'{variable_name} = "{_license[0]}"'
        print(new_line)
        all_license_variables.append(new_line)

    # remove doubles, sort, remove empty
    all_license_variables = list(set(all_license_variables))
    all_license_variables = sorted(all_license_variables)
    all_license_variables = [i for i in all_license_variables if i]

    new_raw_string = (
        start_string + "\n" + "\n".join(all_license_variables) + "\n" + stop_string
    )

    python_full_text = re.sub(
        rf"{start_string}\n((.*\n)*){stop_string}",
        new_raw_string,
        python_full_text,
    )

    print("\nSynonyms\n")
    # Print first lines of LICENSES_SYNONYMS
    start_string = "LICENSES_SYNONYMS = {"
    stop_string = "}"
    license_synonyms = re.findall(
        rf"{start_string}\n((.*\n)*){stop_string}",
        python_full_text,
    )[0][0].split("\n")

    for _license in licenses:
        variable_name = create_variable_name(_license[1])
        new_licenses = f"    {variable_name}.lower() : {variable_name},"
        print(new_licenses)
        license_synonyms.append(new_licenses)
        new_licenses = f'    "{_license[1].lower()}" : {variable_name},'
        print(new_licenses)
        license_synonyms.append(new_licenses)

    # remove doubles, sort, remove empty
    license_synonyms = list(set(license_synonyms))
    license_synonyms = sorted(license_synonyms)
    license_synonyms = [i for i in license_synonyms if i]

    new_raw_string = (
        start_string + "\n" + "\n".join(license_synonyms) + "\n" + stop_string
    )
    python_full_text = re.sub(
        rf"{start_string}\n((.*\n)*){stop_string}",
        new_raw_string,
        python_full_text,
    )

    python_path.write_text(python_full_text)
    exit(1)
