from modules.document_processor import extract_text_from_bytes, process_uploads

def test_txt_extraction():
    text = extract_text_from_bytes("sample.txt", b"Hello LinkSphere\n\nKnowledge graph")
    assert "Hello LinkSphere" in text
    assert "Knowledge graph" in text

def test_unsupported_file():
    try:
        extract_text_from_bytes("sample.docx", b"data")
    except ValueError:
        assert True
    else:
        assert False
