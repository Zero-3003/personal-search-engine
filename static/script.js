// =========================================================
// PERSONAL SEARCH ENGINE - SCRIPT.JS
// =========================================================


// =========================================================
// PAGE LOAD
// =========================================================

document.addEventListener(
    "DOMContentLoaded",
    function () {

        loadDocuments();

        setupUpload();

        setupSearch();

    }
);


// =========================================================
// UPLOAD PDF
// =========================================================

function setupUpload() {

    const uploadForm =
        document.getElementById("uploadForm");


    if (!uploadForm) {
        return;
    }


    uploadForm.addEventListener(
        "submit",
        async function (event) {

            event.preventDefault();


            const fileInput =
                document.getElementById("pdfFile");


            const message =
                document.getElementById("uploadMessage");


            if (!fileInput.files.length) {

                message.innerText =
                    "Please select a PDF file.";

                return;
            }


            const file =
                fileInput.files[0];


            if (!file.name
                .toLowerCase()
                .endsWith(".pdf")) {

                message.innerText =
                    "Only PDF files are allowed.";

                return;
            }


            const formData =
                new FormData();


            formData.append(
                "file",
                file
            );


            message.innerText =
                "Uploading and indexing PDF...";


            try {

                const response =
                    await fetch(
                        "/upload",
                        {
                            method: "POST",
                            body: formData
                        }
                    );


                const result =
                    await response.json();


                if (result.success) {

                    message.innerText =
                        result.message;


                    fileInput.value = "";


                    loadDocuments();

                }

                else {

                    message.innerText =
                        result.message;

                }


            }

            catch (error) {

                console.error(error);

                message.innerText =
                    "An error occurred while uploading the PDF.";

            }

        }
    );

}


// =========================================================
// SEARCH SETUP
// =========================================================

function setupSearch() {

    const searchButton =
        document.getElementById("searchButton");


    const searchInput =
        document.getElementById("searchInput");


    if (!searchButton || !searchInput) {
        return;
    }


    searchButton.addEventListener(
        "click",
        searchNotes
    );


    searchInput.addEventListener(
        "keydown",
        handleEnter
    );

}


// =========================================================
// SEARCH NOTES
// =========================================================

async function searchNotes() {

    const searchInput =
        document.getElementById("searchInput");


    const resultsContainer =
        document.getElementById(
            "searchResults"
        );


    const query =
        searchInput.value.trim();


    if (query === "") {

        resultsContainer.innerHTML = `
            <p>
                Please enter something to search.
            </p>
        `;

        return;
    }


    resultsContainer.innerHTML = `
        <div class="loading">
            Searching your notes...
        </div>
    `;


    try {

        const response =
            await fetch(
                "/search?query=" +
                encodeURIComponent(query)
            );


        const results =
            await response.json();


        displaySearchResults(
            results
        );


    }

    catch (error) {

        console.error(error);


        resultsContainer.innerHTML = `
            <p>
                Error while searching.
            </p>
        `;

    }

}


// =========================================================
// DISPLAY SEARCH RESULTS
// =========================================================

function displaySearchResults(
    results
) {

    const resultsContainer =
        document.getElementById(
            "searchResults"
        );


    if (!results || results.length === 0) {

        resultsContainer.innerHTML = `
            <div class="no-results">
                <h3>No results found</h3>

                <p>
                    Try using different keywords.
                </p>
            </div>
        `;

        return;
    }


    let html = "";


    results.forEach(
        function (result, index) {

            html += `

                <div class="result-card">

                    <h3>
                        ${index + 1}.
                        ${escapeHTML(
                            result.file_name
                        )}
                    </h3>


                    <p class="score">

                        <strong>
                            Relevance Score:
                        </strong>

                        ${result.score}

                    </p>


                    <div class="relevant-content">

                        <strong>
                            Relevant Content:
                        </strong>


                        <p>
                            ${escapeHTML(
                                result.relevant_content
                            )}
                        </p>

                    </div>


                    <button
                        class="view-button"
                        onclick="viewDocument(
                            '${result.document_id}'
                        )"
                    >
                        View Full Note
                    </button>

                </div>

            `;

        }
    );


    resultsContainer.innerHTML =
        html;

}


// =========================================================
// VIEW FULL DOCUMENT
// =========================================================

async function viewDocument(
    documentId
) {

    try {

        const response =
            await fetch(
                "/document/" +
                documentId
            );


        const result =
            await response.json();


        if (!result.success) {

            alert(
                result.message
            );

            return;
        }


        // Open the document in a new tab
        const newWindow =
            window.open(
                "",
                "_blank"
            );


        newWindow.document.write(`

            <!DOCTYPE html>

            <html>

            <head>

                <title>
                    ${escapeHTML(
                        result.file_name
                    )}
                </title>


                <style>

                    body {

                        font-family:
                            Arial,
                            sans-serif;

                        margin: 40px;

                        line-height: 1.7;

                        background:
                            #f5f7f6;

                    }


                    .document {

                        max-width: 900px;

                        margin: auto;

                        background: white;

                        padding: 40px;

                        border-radius: 12px;

                        box-shadow:
                            0 4px 15px
                            rgba(
                                0,
                                0,
                                0,
                                0.08
                            );

                    }


                    h1 {

                        color:
                            #276b5b;

                        margin-bottom:
                            30px;

                    }


                    .content {

                        white-space:
                            pre-wrap;

                    }

                </style>

            </head>


            <body>

                <div class="document">

                    <h1>
                        ${escapeHTML(
                            result.file_name
                        )}
                    </h1>


                    <div class="content">

                        ${escapeHTML(
                            result.content
                        )}

                    </div>

                </div>

            </body>

            </html>

        `);


        newWindow.document.close();


    }

    catch (error) {

        console.error(error);

        alert(
            "Unable to open the document."
        );

    }

}


// =========================================================
// LOAD UPLOADED DOCUMENTS
// =========================================================

async function loadDocuments() {

    const container =
        document.getElementById(
            "uploadedNotes"
        );


    if (!container) {
        return;
    }


    try {

        const response =
            await fetch(
                "/documents"
            );


        const documents =
            await response.json();


        if (!documents ||
            documents.length === 0) {

            container.innerHTML = `
                <p>
                    No notes uploaded yet.
                </p>
            `;

            return;
        }


        let html = "";


        documents.forEach(
            function (document) {

                html += `

                    <div class="document-item">

                        <strong>
                            ${escapeHTML(
                                document.file_name
                            )}
                        </strong>


                        <span>

                            ${document.word_count}
                            words

                        </span>

                    </div>

                `;

            }
        );


        container.innerHTML =
            html;

    }

    catch (error) {

        console.error(error);

        container.innerHTML = `
            <p>
                Unable to load uploaded notes.
            </p>
        `;

    }

}


// =========================================================
// ENTER KEY SEARCH
// =========================================================

function handleEnter(event) {

    if (event.key === "Enter") {

        event.preventDefault();

        searchNotes();

    }

}


// =========================================================
// SECURITY HELPER
// =========================================================

function escapeHTML(
    text
) {

    if (text === null ||
        text === undefined) {

        return "";

    }


    return String(text)

        .replace(
            /&/g,
            "&amp;"
        )

        .replace(
            /</g,
            "&lt;"
        )

        .replace(
            />/g,
            "&gt;"
        )

        .replace(
            /"/g,
            "&quot;"
        )

        .replace(
            /'/g,
            "&#039;"
        );

}