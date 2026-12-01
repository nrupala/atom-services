import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from token_estimator import evaluate, stamp


def test_empty_text_is_zero():
    """Compute r = evaluate({'text': ''}); assert r['estimated_tokens'] == 0; assert r['chars'] == 0."""
    r = evaluate({"text": ""})
    assert r["estimated_tokens"] == 0
    assert r["chars"] == 0


def test_single_word():
    # one word at the generic factor 133 hundredths -> ceil = 2
    """Compute r = evaluate({'text': 'hello'}); assert r['words'] == 1; assert r['estimated_tokens'] == 2."""
    r = evaluate({"text": "hello"})
    assert r["words"] == 1
    assert r["estimated_tokens"] == 2


def test_sentence_estimate_in_range():
    """Set text to 'The quick brown fox jumps over the lazy dog.'; compute r = evaluate({'text': text});
    assert r['words'] == 9; assert r['estimated_tokens'] == 14; assert r['range_low'] <=
    r['estimated_tokens'] <= r['range_high']."""
    text = "The quick brown fox jumps over the lazy dog."
    r = evaluate({"text": text})
    # 9 words (9*133) + 8 single spaces (8*10) + final period (100)
    # = 1377 hundredths -> ceil = 14 tokens
    assert r["words"] == 9
    assert r["estimated_tokens"] == 14
    assert r["range_low"] <= r["estimated_tokens"] <= r["range_high"]


def test_family_changes_factor():
    """Compute text = ' '.join(['word'] * 100); compute gpt = evaluate({'text': text, 'model_family':
    'gpt'}); compute claude = evaluate({'text': text, 'model_family': 'claude'}); assert
    gpt['estimated_tokens'] != claude['estimated_tokens']; assert gpt['model_family'] == 'gpt'."""
    text = " ".join(["word"] * 100)
    gpt = evaluate({"text": text, "model_family": "gpt"})
    claude = evaluate({"text": text, "model_family": "claude"})
    assert gpt["estimated_tokens"] != claude["estimated_tokens"]
    assert gpt["model_family"] == "gpt"


def test_unknown_family_raises():
    """Try: call evaluate({'text': 'x', 'model_family': 'bert'}); on ValueError: assert 'model_family' in
    str(e)."""
    try:
        evaluate({"text": "x", "model_family": "bert"})
    except ValueError as e:
        assert "model_family" in str(e)
    else:
        raise AssertionError("expected ValueError")


def test_numbers_grouped_by_three_digits():
    """Compute r = evaluate({'text': '1234567'}); assert r['estimated_tokens'] == 3."""
    r = evaluate({"text": "1234567"})
    # 7 digits -> 3 started groups -> 300 hundredths -> 3 tokens
    assert r["estimated_tokens"] == 3


def test_cjk_chars_count_one_each():
    """Compute r = evaluate({'text': '你好世界'}); assert r['estimated_tokens'] == 4."""
    r = evaluate({"text": "你好世界"})
    assert r["estimated_tokens"] == 4


def test_messages_add_overhead():
    """Compute one = evaluate({'messages': [{'role': 'user', 'content': 'hello'}]}); assert
    one['message_count'] == 1; assert one['estimated_tokens'] == 6; compute two = evaluate({'messages':
    [{'role': 'user', 'content': 'hello'}, {'role': 'assis…); assert two['estimated_tokens'] == 11."""
    one = evaluate({"messages": [{"role": "user", "content": "hello"}]})
    # content 133 + generic overhead 400 = 533 -> 6 tokens
    assert one["message_count"] == 1
    assert one["estimated_tokens"] == 6
    two = evaluate({"messages": [
        {"role": "user", "content": "hello"},
        {"role": "assistant", "content": "hello"},
    ]})
    assert two["estimated_tokens"] == 11


def test_text_and_messages_conflict():
    """Try: call evaluate({'text': 'x', 'messages': []}); on ValueError: assert 'not both' in str(e)."""
    try:
        evaluate({"text": "x", "messages": []})
    except ValueError as e:
        assert "not both" in str(e)
    else:
        raise AssertionError("expected ValueError")


def test_neither_text_nor_messages():
    """Try: call evaluate({}); on ValueError: assert 'required' in str(e)."""
    try:
        evaluate({})
    except ValueError as e:
        assert "required" in str(e)
    else:
        raise AssertionError("expected ValueError")


def test_message_without_content_raises():
    """Try: call evaluate({'messages': [{'role': 'user'}]}); on ValueError: assert 'content' in str(e)."""
    try:
        evaluate({"messages": [{"role": "user"}]})
    except ValueError as e:
        assert "content" in str(e)
    else:
        raise AssertionError("expected ValueError")


def test_deterministic():
    """Set payload to a dict with keys text; assert evaluate(payload) == evaluate(payload)."""
    payload = {"text": "Determinism check, with punctuation! And 42 numbers."}
    assert evaluate(payload) == evaluate(payload)


def test_method_states_estimate():
    """Compute r = evaluate({'text': 'anything'}); assert 'not a tokenizer count' in r['method']."""
    r = evaluate({"text": "anything"})
    assert "not a tokenizer count" in r["method"]


def test_range_brackets_estimate():
    """Compute r = evaluate({'text': ' '.join(['payload'] * 40)}); assert r['range_low'] <
    r['estimated_tokens'] < r['range_high']."""
    r = evaluate({"text": " ".join(["payload"] * 40)})
    assert r["range_low"] < r["estimated_tokens"] < r["range_high"]


def test_stamp_renders():
    """Compute s = stamp(evaluate({'text': 'hello world'})); assert s.startswith('TOKEN ESTIMATOR'); assert
    'estimated_tokens' in s."""
    s = stamp(evaluate({"text": "hello world"}))
    assert s.startswith("TOKEN ESTIMATOR")
    assert "estimated_tokens" in s
