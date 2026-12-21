These are some snippets of the notes I made during the learning phase

# VECTOR DATABASES

## Ingestion phase

ingest raw data -> generate embeddings -> store vectors -> vector indexing

## retrieval phase

user query -> generate embeddings -> do similarity search in the stored vectors  
-> post processing (results ranked by similarity score and metadata filters applied)  
-> top k results sent

## need?

for strucutured/ semi structured data, we use traditional databases which perform keyword based search  
for unstructured data, we need vector databases which perform semantic search

## vector

vector - one dimensional array of numebers where each number represents a feature of the object  
number of dimensions of a vector is equal to the number of features in the object

## cosine similarity

cosine similarity -  calculate the angle between two vectors and the angle gives the similarity  
1 - most similar (0 deg)  
-1 - least similar (180 deg)  
used in search engines, recommendation systems, RAG pipelines

## euclidean distance

euclidean distance - measures the straight line distance between two vectors  
used in GPS systems, robotics, physical distance calculations, spatial problems  
where actual distance matters more than similarity

## tokenization, sub word tokenization

raw data -> tokens by tokenization -> embedding model generates embeddings

## word canvas 3d is pretty cool

## types of embeddings

word embeddings - takes individual words at a time, lacks context
text embeddings - sends entire sentences or paragraphs at once
multimodel embeddings - can also add images 

## PCA

principal component analysis -  technique used to reduce the number of dimensions in data while keeping as much information as possible


# VECTOR DATABASE ARCHITECTURE

## write path

raw data -> embedding model generates vectors -> vectors and metadata stored -> index updated

## storage

vectors are stored with their original data or a reference to it, along with metadata

## index

vector index organizes vectors to make similarity search faster

## query path

user query -> embedding model generates query vector -> vector index finds similar vectors -> metadata filters applied -> top k results returned


<h1> RAG</h1>

- document loaders
- text splitters
- vector databases
- retrievers

<h2>Document loaders </h2>
components in langchain used to load data from various sources into a standardized format (usually as doc objects) which can then be used for chunking, embedding, retrieval and generation\
each document object has page_content and metadata (source etc)

- TextLoader
- PyPDFLoader - works page wise, creates one document object per page
- WebBaseLoader - to load and extract text content from web pages(URLs). works well with static pages (text). uses BeautifulSoup
- CSVLoader - to load CSV files. Allocates one document object per entry in the CSV file.
- DirectoryLoader - loads multiple files in a directory

lazy_load() - loads on demand, unlike normal load(). returns a generator of document objects. docs are not all loaded at once, they're fetched as needed.


<h2> Text Splitting </h2>
Process of breaking large chunks of text into smaller chunks that an LLM can manage effectively.

- length based text splitting - fixed char/token length. splitter object has chunk size, chunk overlap and separator
- recursive character text splitting - (higher preference splitting)paragraphs->lines->words->characters(low). It's the most used
- document structure based - extension of recursive character text splitter. For special type of documents like codes, markdown files. Uses different separators like class, def, etc.
- semantic meaning based - still experimental. Compares line by line semantic store to split

<h2> Vector Stores </h2>
a system designed to store and retrieve data represented as numerical vectors

Key Features
1. Storage - in memory (ram) or on disk
2. Similarity search
3. Indexing - for fast high similarity searches. Eg - clustering, nearest neighbour
4. CRUD operations - manage the lifecycle of data. creating, reading, updating, deleting

ChromaDB - tenant->database->collection->doc


<h2>BM25</h2>
BM25 stands for Best Matching 25. It is a ranking algorithm used by search engines to identify documents relevant to a search query.

BM25 primarily considers three things:
1. Term frequency (TF): How often does a query word appear in a chunk?
2. Inverse document frequency (IDF): How rare or informative is that word across all chunks?
3. Document length: How long is the chunk compared with other chunks?

RRF(reciprocal rank fusion) combines rankings instead of combining raw scores. Used for fusion of keyword and semantic search here. sum of 1/60+rank

