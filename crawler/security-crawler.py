import requests
from bs4 import BeautifulSoup
import argparse
from urllib.parse import urljoin
import json
from tqdm import tqdm

def main(target_url, keyword, year, publication):
    # Fetch the listing page
    response = requests.get(target_url)
    soup = BeautifulSoup(response.text, 'html.parser')

    # Collect matching links
    links = soup.find_all('a', href=True)  # Find all links
    specific_links = [link['href'] for link in links if keyword in link['href']]  # Keep links containing the keyword

    # Set for de-duplication
    visited_links = set()

    # List of all results
    results = []

    # Visit each link, extract info, show progress bar
    for link in tqdm(specific_links, desc="Crawling links", unit="link"):
        full_link = urljoin(target_url, link)  # Resolve relative links with urljoin

        # Skip already visited links
        if full_link in visited_links:
            continue

        # Mark as visited
        visited_links.add(full_link)

        try:
            link_response = requests.get(full_link)
            link_response.raise_for_status()  # Ensure the request succeeded
            link_soup = BeautifulSoup(link_response.text, 'html.parser')

            # Extract required info
            if publication == 'security':
                title = link_soup.select_one('#page-title').get_text(strip=True) if link_soup.select_one('#page-title') else 'No title'
                abstract = link_soup.select_one('.field-name-field-paper-description').get_text(strip=True) if link_soup.select_one('.field-name-field-paper-description') else 'No abstract'
                author = link_soup.select_one('.field-name-field-paper-people-text').get_text(strip=True) if link_soup.select_one('.field-name-field-paper-people-text') else 'No author info'
            elif publication == 'ccs':
                title = link_soup.select_one('h1[property=name]').get_text(strip=True) if link_soup.select_one('h1[property=name]') else 'No title'
                abstract = link_soup.select_one('section#abstract').get_text(strip=True) if link_soup.select_one('section#abstract') else 'No abstract'
                author = link_soup.select_one('div.contributors').get_text(strip=True) if link_soup.select_one('div.contributors') else 'No author info'
            elif publication == 'ndss':
                title = link_soup.select_one('h1.entry-title').get_text(strip=True) if link_soup.select_one('h1.entry-title') else 'No title'
                abstract = link_soup.select_one('div.paper-data').get_text(strip=True) if link_soup.select_one('div.paper-data') else 'No abstract'
                author = link_soup.select_one('div.entry-content strong').get_text(strip=True) if link_soup.select_one('div.entry-content strong') else 'No author info'
                # Strip the author part from the abstract
                abstract = abstract.replace(author, "").strip()
            else:
                print("Unsupported publication type")
                break

            if title == "No title":
                print(full_link, "invalid link")
                continue

            # Build JSON object
            result = {
                'title': title,
                'abstract': abstract,
                'author': author,
                'year': year,
                'publication': publication,
                'link': full_link,
                'comment': '',
            }
            results.append(result)

        except requests.RequestException as e:
            print(f'Request error: {e} | link: {full_link}')

    # Save results as JSON file
    output_filename = f"{publication}-{year}.json"
    with open(output_filename, 'w', encoding='utf-8') as json_file:
        json.dump(results, json_file, ensure_ascii=False, indent=2)

    print(f"Data saved to {output_filename}")

if __name__ == "__main__":
    # Create argument parser
    parser = argparse.ArgumentParser(description='Crawl links on a page and extract paper info')
    parser.add_argument('-t', '--target-url', type=str, required=True, help='URL of the target page')
    parser.add_argument('-k', '--keyword', type=str, required=True, help='Keyword used to filter links')
    parser.add_argument('-y', '--year', type=str, required=True, help='Publication year')
    parser.add_argument('-p', '--publication', type=str, required=True, help='Publication / venue')

    # Parse command-line arguments
    args = parser.parse_args()

    # Call main
    main(args.target_url, args.keyword, args.year, args.publication)
