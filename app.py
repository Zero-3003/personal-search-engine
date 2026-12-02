from flask import Flask, render_template, request, jsonify
import fitz
import os
import re
from collections import Counter


app = Flask(__name__)


# =========================================================
# FILE LOCATIONS
# =========================================================

DATA_FOLDER = "data"

DOCUMENTS_FILE = os.path.join(
    DATA_FOLDER,
    "documents.txt"
)

INDEX_FILE = os.path.join(
    DATA_FOLDER,
    "index.txt"
)


# =========================================================
# CREATE DATA FOLDER AND FILES
# =========================================================

os.makedirs(
    DATA_FOLDER,
    exist_ok=True
)


if not os.path.exists(DOCUMENTS_FILE):

    open(
        DOCUMENTS_FILE,
        "w",
        encoding="utf-8"
    ).close()


if not os.path.exists(INDEX_FILE):

    open(
        INDEX_FILE,
        "w",
        encoding="utf-8"
    ).close()


# =========================================================
# STOP WORDS
# =========================================================

STOP_WORDS = {
    "what",
    "is",
    "are",
    "the",
    "a",
    "an",
    "of",
    "to",
    "in",
    "on",
    "for",
    "and",
    "or",
    "can",
    "how",
    "many",
    "does",
    "do",
    "you",
    "your",
    "with",
    "from",
    "this",
    "that",
    "it",
    "be",
    "as",
    "by",
    "at",
    "which",
    "who",
    "when",
    "where",
    "why"
}


# =========================================================
# TEXT PROCESSING
# =========================================================

def process_text(text):

    # Convert to lowercase
    text = text.lower()

    # Replace special characters
    text = re.sub(
        r"[^a-z0-9\s]",
        " ",
        text
    )

    # Split into words
    words = text.split()

    # Remove very small words
    words = [
        word
        for word in words
        if len(word) > 1
    ]

    return words


# =========================================================
# PROCESS QUERY
# =========================================================

def process_query(query):

    words = process_text(
        query
    )

    # Remove common stop words
    words = [
        word
        for word in words
        if word not in STOP_WORDS
    ]

    return words


# =========================================================
# PDF TEXT EXTRACTION
# =========================================================

def extract_pdf_text(pdf_file):

    pdf = fitz.open(
        stream=pdf_file.read(),
        filetype="pdf"
    )

    text = ""

    for page in pdf:

        page_text = page.get_text()

        text += page_text

        text += "\n"

    pdf.close()

    return text


# =========================================================
# LOAD DOCUMENTS
# =========================================================

def load_documents():

    documents = {}

    if not os.path.exists(
        DOCUMENTS_FILE
    ):
        return documents


    with open(
        DOCUMENTS_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            line = line.strip()

            if line == "":
                continue


            # Format:
            # ID|filename|word_count|content

            parts = line.split(
                "|",
                3
            )


            if len(parts) != 4:
                continue


            document_id = parts[0]

            file_name = parts[1]

            word_count = parts[2]

            content = parts[3]


            try:

                word_count = int(
                    word_count
                )

            except ValueError:

                word_count = 0


            documents[
                document_id
            ] = {

                "file_name":
                    file_name,

                "word_count":
                    word_count,

                "content":
                    content

            }


    return documents


# =========================================================
# SAVE DOCUMENT
# =========================================================

def save_document(
    document_id,
    file_name,
    word_count,
    content
):

    # -----------------------------------------------------
    # IMPORTANT FIX
    # -----------------------------------------------------
    # PDF text contains many new lines.
    # We convert all whitespace into spaces so that
    # the complete document stays on ONE line in
    # documents.txt.
    # -----------------------------------------------------

    content = re.sub(
        r"\s+",
        " ",
        content
    ).strip()


    # Remove separator character
    file_name = file_name.replace(
        "|",
        ""
    )

    content = content.replace(
        "|",
        " "
    )


    with open(
        DOCUMENTS_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            f"{document_id}|"
            f"{file_name}|"
            f"{word_count}|"
            f"{content}\n"
        )


# =========================================================
# LOAD INVERTED INDEX
# =========================================================

def load_index():

    inverted_index = {}


    if not os.path.exists(
        INDEX_FILE
    ):
        return inverted_index


    with open(
        INDEX_FILE,
        "r",
        encoding="utf-8"
    ) as file:

        for line in file:

            line = line.strip()

            if line == "":
                continue


            parts = line.split(
                "|"
            )


            if len(parts) != 3:
                continue


            keyword = parts[0]

            document_id = parts[1]


            try:

                frequency = int(
                    parts[2]
                )

            except ValueError:

                continue


            if keyword not in inverted_index:

                inverted_index[
                    keyword
                ] = {}


            inverted_index[
                keyword
            ][
                document_id
            ] = frequency


    return inverted_index


# =========================================================
# SAVE INDEX ENTRY
# =========================================================

def save_index_entry(
    keyword,
    document_id,
    frequency
):

    with open(
        INDEX_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(
            f"{keyword}|"
            f"{document_id}|"
            f"{frequency}\n"
        )


# =========================================================
# GENERATE DOCUMENT ID
# =========================================================

def generate_document_id(
    documents
):

    if len(documents) == 0:

        return "1"


    numbers = []


    for document_id in documents:

        try:

            numbers.append(
                int(document_id)
            )

        except ValueError:

            pass


    if len(numbers) == 0:

        return "1"


    return str(
        max(numbers) + 1
    )


# =========================================================
# CHECK DUPLICATE DOCUMENT
# =========================================================

def find_duplicate_document(
    documents,
    file_name
):

    for document_id, document in documents.items():

        if (
            document["file_name"].lower()
            ==
            file_name.lower()
        ):

            return document_id


    return None


# =========================================================
# GET RELEVANT CONTENT
# =========================================================

def get_relevant_content(
    content,
    query_words
):

    if not content:

        return (
            "No relevant content found."
        )


    # Normalize whitespace
    content = re.sub(
        r"\s+",
        " ",
        content
    ).strip()


    # -----------------------------------------------------
    # FIRST: SEARCH SENTENCES
    # -----------------------------------------------------

    sentences = re.split(
        r"(?<=[.!?])\s+",
        content
    )


    scored_sentences = []


    for sentence in sentences:

        sentence_words = process_text(
            sentence
        )


        if len(sentence_words) == 0:

            continue


        score = 0


        for word in query_words:

            if word in sentence_words:

                score += 1


        if score > 0:

            scored_sentences.append(
                (
                    score,
                    sentence.strip()
                )
            )


    # -----------------------------------------------------
    # SORT SENTENCES
    # -----------------------------------------------------

    scored_sentences.sort(
        key=lambda item: item[0],
        reverse=True
    )


    # -----------------------------------------------------
    # RETURN BEST SENTENCES
    # -----------------------------------------------------

    if scored_sentences:

        selected_sentences = []


        for score, sentence in scored_sentences[:3]:

            selected_sentences.append(
                sentence
            )


        result = " ".join(
            selected_sentences
        )


        if len(result) > 800:

            result = result[:800]

            result = result.rsplit(
                " ",
                1
            )[0]

            result += "..."


        return result


    # -----------------------------------------------------
    # FALLBACK: WORD WINDOW
    # -----------------------------------------------------

    content_words = content.split()


    normalized_words = []

    for word in content_words:

        clean_word = re.sub(
            r"[^a-z0-9]",
            "",
            word.lower()
        )

        normalized_words.append(
            clean_word
        )


    for query_word in query_words:

        for index, word in enumerate(
            normalized_words
        ):

            if word == query_word:

                start = max(
                    0,
                    index - 20
                )


                end = min(
                    len(content_words),
                    index + 40
                )


                result = " ".join(
                    content_words[
                        start:end
                    ]
                )


                return (
                    "..." +
                    result +
                    "..."
                )


    # -----------------------------------------------------
    # LAST FALLBACK
    # -----------------------------------------------------

    if len(content) > 500:

        return (
            content[:500] +
            "..."
        )


    return content


# =========================================================
# CLEAN DUPLICATE DOCUMENTS
# =========================================================

def clean_duplicate_documents():

    documents = load_documents()


    unique_documents = {}

    seen_names = set()


    for document_id, document in documents.items():

        file_name = (
            document["file_name"]
            .lower()
            .strip()
        )


        if file_name in seen_names:

            continue


        seen_names.add(
            file_name
        )


        unique_documents[
            document_id
        ] = document


    # -----------------------------------------------------
    # REWRITE DOCUMENTS FILE
    # -----------------------------------------------------

    with open(
        DOCUMENTS_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        for document_id, document in unique_documents.items():

            content = re.sub(
                r"\s+",
                " ",
                document["content"]
            ).strip()


            file.write(
                f"{document_id}|"
                f"{document['file_name']}|"
                f"{document['word_count']}|"
                f"{content}\n"
            )


    # -----------------------------------------------------
    # REBUILD INDEX
    # -----------------------------------------------------

    with open(
        INDEX_FILE,
        "w",
        encoding="utf-8"
    ) as file:

        for document_id, document in unique_documents.items():

            words = process_text(
                document["content"]
            )


            word_frequency = Counter(
                words
            )


            for keyword, frequency in word_frequency.items():

                file.write(
                    f"{keyword}|"
                    f"{document_id}|"
                    f"{frequency}\n"
                )


# =========================================================
# HOME PAGE
# =========================================================

@app.route("/")
def home():

    return render_template(
        "index.html"
    )


# =========================================================
# UPLOAD PDF
# =========================================================

@app.route(
    "/upload",
    methods=["POST"]
)
def upload_pdf():

    if "file" not in request.files:

        return jsonify({

            "success": False,

            "message":
                "No file selected."

        })


    file = request.files[
        "file"
    ]


    if file.filename == "":

        return jsonify({

            "success": False,

            "message":
                "Please select a PDF."

        })


    if not file.filename.lower().endswith(
        ".pdf"
    ):

        return jsonify({

            "success": False,

            "message":
                "Only PDF files are allowed."

        })


    try:

        # -------------------------------------------------
        # EXTRACT TEXT
        # -------------------------------------------------

        text = extract_pdf_text(
            file
        )


        if text.strip() == "":

            return jsonify({

                "success": False,

                "message":
                    "No readable text found in PDF."

            })


        # -------------------------------------------------
        # LOAD EXISTING DOCUMENTS
        # -------------------------------------------------

        documents = load_documents()


        # -------------------------------------------------
        # DUPLICATE CHECK
        # -------------------------------------------------

        duplicate_id = find_duplicate_document(
            documents,
            file.filename
        )


        if duplicate_id is not None:

            return jsonify({

                "success": False,

                "duplicate": True,

                "message":
                    file.filename +
                    " is already uploaded."

            })


        # -------------------------------------------------
        # GENERATE ID
        # -------------------------------------------------

        document_id = generate_document_id(
            documents
        )


        # -------------------------------------------------
        # PROCESS TEXT
        # -------------------------------------------------

        words = process_text(
            text
        )


        # -------------------------------------------------
        # CREATE WORD FREQUENCY
        # -------------------------------------------------

        word_frequency = Counter(
            words
        )


        # -------------------------------------------------
        # SAVE DOCUMENT
        # -------------------------------------------------

        save_document(

            document_id,

            file.filename,

            len(words),

            text

        )


        # -------------------------------------------------
        # CREATE INVERTED INDEX
        # -------------------------------------------------

        for keyword, frequency in word_frequency.items():

            save_index_entry(

                keyword,

                document_id,

                frequency

            )


        return jsonify({

            "success": True,

            "message":
                file.filename +
                " uploaded and indexed successfully."

        })


    except Exception as error:

        return jsonify({

            "success": False,

            "message":
                "Error: " +
                str(error)

        })


# =========================================================
# SEARCH
# =========================================================

@app.route(
    "/search",
    methods=["GET"]
)
def search():

    query = request.args.get(
        "query",
        ""
    )


    if query.strip() == "":

        return jsonify([])


    # -----------------------------------------------------
    # LOAD DATA
    # -----------------------------------------------------

    documents = load_documents()

    inverted_index = load_index()


    # -----------------------------------------------------
    # PROCESS QUERY
    # -----------------------------------------------------

    query_words = process_query(
        query
    )


    if len(query_words) == 0:

        return jsonify([])


    # -----------------------------------------------------
    # INVERTED INDEX SEARCH
    # -----------------------------------------------------

    scores = {}


    matched_words = {}


    for word in query_words:

        if word not in inverted_index:

            continue


        document_list = inverted_index[
            word
        ]


        for document_id, frequency in document_list.items():

            if document_id not in documents:

                continue


            if document_id not in scores:

                scores[
                    document_id
                ] = 0


            if document_id not in matched_words:

                matched_words[
                    document_id
                ] = set()


            matched_words[
                document_id
            ].add(word)


            # Frequency-based score
            scores[
                document_id
            ] += frequency


    # -----------------------------------------------------
    # IF NOTHING MATCHED
    # -----------------------------------------------------

    if not scores:

        return jsonify([])


    # -----------------------------------------------------
    # SORT RESULTS
    # -----------------------------------------------------

    sorted_results = sorted(

        scores.items(),

        key=lambda item: item[1],

        reverse=True

    )


    # -----------------------------------------------------
    # PREPARE RESULTS
    # -----------------------------------------------------

    results = []


    for document_id, raw_score in sorted_results:

        document = documents.get(
            document_id
        )


        if document is None:

            continue


        # -------------------------------------------------
        # MATCHED QUERY WORDS
        # -------------------------------------------------

        matched_count = len(
            matched_words.get(
                document_id,
                set()
            )
        )


        total_query_words = len(
            set(query_words)
        )


        # -------------------------------------------------
        # FINAL RELEVANCE SCORE
        # -------------------------------------------------

        if total_query_words > 0:

            relevance_score = round(

                (
                    matched_count
                    /
                    total_query_words
                )
                * 100,

                2

            )

        else:

            relevance_score = 0


        # -------------------------------------------------
        # GET RELEVANT CONTENT
        # -------------------------------------------------

        relevant_content = get_relevant_content(

            document["content"],

            query_words

        )


        # -------------------------------------------------
        # ADD RESULT
        # -------------------------------------------------

        results.append({

            "document_id":
                document_id,

            "file_name":
                document["file_name"],

            "score":
                relevance_score,

            "word_count":
                document["word_count"],

            "relevant_content":
                relevant_content

        })


    return jsonify(
        results
    )


# =========================================================
# GET ALL DOCUMENTS
# =========================================================

@app.route(
    "/documents"
)
def get_documents():

    documents = load_documents()


    results = []


    for document_id, document in documents.items():

        results.append({

            "document_id":
                document_id,

            "file_name":
                document["file_name"],

            "word_count":
                document["word_count"]

        })


    return jsonify(
        results
    )


# =========================================================
# VIEW FULL DOCUMENT
# =========================================================

@app.route(
    "/document/<document_id>"
)
def get_document(
    document_id
):

    documents = load_documents()


    if document_id not in documents:

        return jsonify({

            "success": False,

            "message":
                "Document not found."

        })


    document = documents[
        document_id
    ]


    return jsonify({

        "success": True,

        "file_name":
            document["file_name"],

        "content":
            document["content"]

    })


# =========================================================
# CLEAN OLD DUPLICATES
# =========================================================

clean_duplicate_documents()


# =========================================================
# RUN APPLICATION
# =========================================================

if __name__ == "__main__":

    app.run(
        debug=True
    )