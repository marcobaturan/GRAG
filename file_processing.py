
import pandas as pd
from langchain_community.document_loaders import (
    TextLoader,
    CSVLoader,
    PyPDFLoader,
    Docx2txtLoader,
    UnstructuredHTMLLoader,
)

def get_file_extension(file_path):
    return file_path.split(".")[-1].lower()

def load_documents_from_file(file_path):
    extension = get_file_extension(file_path)
    
    if extension == "csv":
        return CSVLoader(file_path=file_path, encoding="utf-8").load()
    elif extension == "txt":
        return TextLoader(file_path).load()
    elif extension == "pdf":
        return PyPDFLoader(file_path).load()
    elif extension == "docx":
        return Docx2txtLoader(file_path).load()
    elif extension in ["html", "htm"]:
        return UnstructuredHTMLLoader(file_path).load()
    elif extension in ["xlsx", "xls"]:
        df = pd.read_excel(file_path)
        return df.to_string()
    else:
        return None
