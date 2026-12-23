"""The vision engines are told the real type of the image they are sent (fake SDKs)."""

import base64
import io
import sys
from types import SimpleNamespace
from unittest.mock import MagicMock

import pytest

import ocracy

PIL_Image = pytest.importorskip("PIL.Image")


def _encoded(fmt, mode="RGB"):
    buffer = io.BytesIO()
    PIL_Image.new(mode, (4, 3)).save(buffer, format=fmt)
    return buffer.getvalue()


def _sent_by_claude(monkeypatch, image):
    client = MagicMock()
    client.messages.create.return_value = SimpleNamespace(content=[])
    module = SimpleNamespace(Anthropic=lambda **_: client)
    monkeypatch.setitem(sys.modules, "anthropic", module)
    ocracy.ocr(image, backend="claude-vision", api_key="k")
    (message,) = client.messages.create.call_args.kwargs["messages"]
    source = message["content"][0]["source"]
    return source["media_type"], base64.b64decode(source["data"])


def _of_data_url(url):
    media_type, data = url.removeprefix("data:").split(";base64,")
    return media_type, base64.b64decode(data)


def _sent_by_gpt(monkeypatch, image):
    client = MagicMock()
    client.chat.completions.create.return_value.choices[0].message.content = "text"
    monkeypatch.setitem(
        sys.modules, "openai", SimpleNamespace(OpenAI=lambda **_: client)
    )
    ocracy.ocr(image, backend="gpt-4o-vision", api_key="k")
    (message,) = client.chat.completions.create.call_args.kwargs["messages"]
    return _of_data_url(message["content"][1]["image_url"]["url"])


def _sent_by_mistral(monkeypatch, image):
    client = MagicMock()
    client.ocr.process.return_value = SimpleNamespace(pages=[])
    monkeypatch.setitem(
        sys.modules, "mistralai", SimpleNamespace(Mistral=lambda **_: client)
    )
    ocracy.ocr(image, backend="mistral-ocr", api_key="k")
    return _of_data_url(client.ocr.process.call_args.kwargs["document"]["image_url"])


engines = pytest.mark.parametrize(
    "sent_by", [_sent_by_claude, _sent_by_gpt, _sent_by_mistral]
)


@engines
@pytest.mark.parametrize("fmt", ["PNG", "JPEG", "GIF", "WEBP"])
def test_a_format_the_services_read_is_sent_as_it_is(monkeypatch, tmp_path, sent_by, fmt):
    data = _encoded(fmt)
    path = tmp_path / "scan.png"  # the name says nothing
    path.write_bytes(data)
    assert sent_by(monkeypatch, str(path)) == (f"image/{fmt.lower()}", data)


@engines
@pytest.mark.parametrize("fmt, mode", [("BMP", "RGB"), ("TIFF", "CMYK"), ("TIFF", "1")])
def test_another_format_is_sent_as_png(monkeypatch, sent_by, fmt, mode):
    media_type, data = sent_by(monkeypatch, _encoded(fmt, mode))
    assert media_type == "image/png"
    image = PIL_Image.open(io.BytesIO(data))
    assert (image.format, image.size) == ("PNG", (4, 3))


@engines
def test_a_pil_image_is_sent_as_png(monkeypatch, sent_by):
    media_type, data = sent_by(monkeypatch, PIL_Image.new("RGB", (4, 3)))
    assert media_type == "image/png" and data.startswith(b"\x89PNG")


@engines
def test_what_is_not_an_image_is_left_to_the_service(monkeypatch, sent_by):
    assert sent_by(monkeypatch, b"%PDF-1.7 ...") == ("image/png", b"%PDF-1.7 ...")


def test_of_several_pages_the_first_is_sent_with_a_warning(monkeypatch):
    buffer = io.BytesIO()
    pages = [PIL_Image.new("L", (4, 3), color) for color in (10, 20)]
    pages[0].save(buffer, format="TIFF", save_all=True, append_images=pages[1:])
    with pytest.warns(UserWarning, match="first of the 2 pages"):
        _, data = _sent_by_claude(monkeypatch, buffer.getvalue())
    assert PIL_Image.open(io.BytesIO(data)).getpixel((0, 0)) == 10


@pytest.mark.filterwarnings("error::DeprecationWarning")
@pytest.mark.parametrize("mode", ["I;16", "I;16B", "I"])
def test_sixteen_bit_pixels_are_kept(monkeypatch, mode):
    buffer = io.BytesIO()
    PIL_Image.new("I", (4, 3), 40_000).convert(mode).save(buffer, format="TIFF")
    _, data = _sent_by_claude(monkeypatch, buffer.getvalue())
    assert PIL_Image.open(io.BytesIO(data)).getpixel((0, 0)) == 40_000


def test_without_pillow_other_bytes_are_sent_as_before(monkeypatch):
    monkeypatch.setitem(sys.modules, "PIL", None)
    data = b"%PDF-1.7 ..."
    assert _sent_by_claude(monkeypatch, data) == ("image/png", data)
