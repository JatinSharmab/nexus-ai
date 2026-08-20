from rag.chunking import chunk_text, normalize_whitespace


def test_normalize_whitespace():
    assert normalize_whitespace("  hello   world \n") == "hello world"


def test_short_text_is_single_chunk():
    assert chunk_text("hello world", chunk_size=50, overlap=10) == ["hello world"]


def test_empty_text():
    assert chunk_text("   \n\t  ", chunk_size=50, overlap=10) == []


def test_overlap_and_word_boundary():
    text = "alpha beta gamma delta epsilon zeta eta theta"
    chunks = chunk_text(text, chunk_size=20, overlap=5)
    assert len(chunks) >= 2
    assert all(len(chunk) <= 20 for chunk in chunks)
    joined = " ".join(chunks)
    assert "alpha" in joined
    assert "theta" in joined


def test_invalid_overlap():
    try:
        chunk_text("hello", chunk_size=10, overlap=10)
        assert False, "expected ValueError"
    except ValueError:
        pass
