// https://www.sigsac.org/ccs/CCS2023/tocs/tocs-ccs23.html
// Initialize results array
const results = [];

// Get all h5 elements
const h5Elements = document.querySelectorAll('h5');

// Iterate over each h5 element
h5Elements.forEach(h5 => {
    // Extract title and link
    const titleElement = h5.querySelector('a');
    const title = titleElement ? titleElement.textContent.trim() : 'No title';
    const link = titleElement ? titleElement.href : '';

    // Extract authors
    const nextUl = h5.nextElementSibling;
    let authors = '';
    if (nextUl && nextUl.tagName === 'UL') {
        authors = Array.from(nextUl.children).map(author => author.textContent.trim()).join(', ');
    }

    // Extract abstract
    const abstracts = [];
    let nextElement = nextUl ? nextUl.nextElementSibling : null;
    while (nextElement && nextElement.tagName === 'P') {
        abstracts.push(nextElement.textContent.trim());
        nextElement = nextElement.nextElementSibling;
    }
    const abstract = abstracts.join(' '); // Join abstract paragraphs into one string

    // Build JSON object
    const result = {
        title: title,
        author: authors,
        abstract: abstract,
        year: '2023',
        publication: 'ccs',
        link: link,
        comment: ''
    };

    // Append result to array
    results.push(result);
});

// Print results
console.log(JSON.stringify(results, null, 2));
