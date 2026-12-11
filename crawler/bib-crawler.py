import argparse
import json
import bibtexparser

def parse_bibtex(bibtex_content, year, publication):
    results = []

    # Parse BibTeX content
    bib_data = bibtexparser.loads(bibtex_content)

    for entry in bib_data.entries:
        # Extract required fields
        title = entry.get('title', 'No title').strip()
        author = entry.get('author', 'No author info').strip()
        abstract = entry.get('abstract', 'No abstract').strip()
        url = entry.get('url', 'No link').strip()

        # Build JSON object
        result = {
            'title': title,
            'author': author,
            'abstract': abstract,
            'year': year,
            'publication': publication,
            'link': url,
            'comment': ''
        }
        results.append(result)

    return results

def main(input_file, year, publication):
    # Read BibTeX file
    with open(input_file, 'r', encoding='utf-8') as file:
        bibtex_content = file.read()

    # Parse BibTeX content
    json_results = parse_bibtex(bibtex_content, year, publication)

    # Save results as JSON file
    output_filename = f"{publication}-{year}.json"
    with open(output_filename, 'w', encoding='utf-8') as json_file:
        json.dump(json_results, json_file, ensure_ascii=False, indent=2)

    print(f"Data saved to {output_filename}")

if __name__ == "__main__":
    # Create argument parser
    parser = argparse.ArgumentParser(description='Extract BibTeX entries and convert them to JSON')
    parser.add_argument('-f', '--file', type=str, required=True, help='File containing BibTeX entries')
    parser.add_argument('-y', '--year', type=str, required=True, help='Publication year')
    parser.add_argument('-p', '--publication', type=str, required=True, help='Publication / venue')

    # Parse command-line arguments
    args = parser.parse_args()

    # Call main
    main(args.file, args.year, args.publication)
