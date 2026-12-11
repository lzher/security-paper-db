# go to https://www.computer.org/csdl/proceedings/sp/2024/1RjE8VKKk1y, and "generate citations"
# for sp, icse
# sp: 
# icse: https://www.computer.org/csdl/proceedings/10548016
import json
import argparse
import re

def parse_entries(entries, year, publication):
    results = []

    # Regex used to extract fields
    entry_pattern = re.compile(
        r'^(?P<authors>.+?),\s+"(?P<title>.+?),".+\n'
        r'doi:.*\n'
        r'keywords:.*\n'
        r'Abstract:\s+(?P<abstract>.+?)\s*\n'
        r'url:\s+(?P<link>.+)$',
        re.DOTALL | re.MULTILINE
    )

    for entry in entries.strip().split('\n\n'):
        match = entry_pattern.match(entry)
        if match:
            # Extract fields
            authors = match.group('authors')
            title = match.group('title')
            abstract = match.group('abstract').strip()
            link = match.group('link').strip()
            
            # Build JSON object
            result = {
                'author': authors,
                'title': title,
                'abstract': abstract,
                'year': year,
                'publication': publication,
                'link': link,
                'comment': ''
            }
            results.append(result)

    return results

def main(input_file, year, publication):
    # Read entries from input file
    with open(input_file, 'r', encoding='utf-8') as file:
        input_data = file.read()

    # Parse entries
    json_results = parse_entries(input_data, year, publication)

    # Write results as JSON
    output_filename = f"{publication}-{year}.json"
    with open(output_filename, 'w', encoding='utf-8') as json_file:
        json.dump(json_results, json_file, ensure_ascii=False, indent=2)

    print(f"Data saved to {output_filename}")

if __name__ == "__main__":
    # Create argument parser
    parser = argparse.ArgumentParser(description='Convert citation entries to JSON')
    parser.add_argument('-f', '--file', type=str, required=True, help='Input file with citation entries')
    parser.add_argument('-y', '--year', type=str, required=True, help='Publication year')
    parser.add_argument('-p', '--publication', type=str, required=True, help='Publication / venue')

    # Parse command-line arguments
    args = parser.parse_args()

    # Call main
    main(args.file, args.year, args.publication)
