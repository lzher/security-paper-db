// Initialize results array
const results = [];

// Extract all titles
const titleElements = document.querySelectorAll('h3 a');
const titles = Array.from(titleElements).map(titleElement => ({
    title: titleElement.textContent.trim(),
    link: titleElement.href // Extract link
}));

// Extract all authors
const authorElements = document.querySelectorAll('ul.DLauthors');
const authorsList = Array.from(authorElements).map(authorsElement => {
    return Array.from(authorsElement.children).map(author => author.textContent.trim()).join(', ');
});

// Extract all abstracts
const abstractElements = document.querySelectorAll('div.DLabstract');
const abstracts = Array.from(abstractElements).map(abstractElement => abstractElement.textContent.trim());

// Use the shortest length so arrays stay aligned
const maxLength = Math.min(titles.length, authorsList.length, abstracts.length);

// Build JSON objects
for (let i = 0; i < maxLength; i++) {
    results.push({
        title: titles[i].title,
        author: authorsList[i],
        abstract: abstracts[i],
        year: '2022',
        publication: 'ccs',
        link: titles[i].link,
        comment: ''
    });
}

// Print results
console.log(JSON.stringify(results, null, 2));
