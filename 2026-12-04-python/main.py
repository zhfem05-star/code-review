def iter_content(
    self, chunk_size: int | None = 1, decode_unicode: bool = False
) -> Iterator[str | bytes]:
    """(docstring 생략)"""

    def generate() -> Generator[bytes, None, None]:
        # Special case for urllib3.
        if hasattr(self.raw, "stream"):
            try:
                yield from self.raw.stream(chunk_size, decode_content=True)
            except ProtocolError as e:
                raise ChunkedEncodingError(e)
            except DecodeError as e:
                raise ContentDecodingError(e)
            except ReadTimeoutError as e:
                raise ConnectionError(e)
            except SSLError as e:
                raise RequestsSSLError(e)
        else:
            # Standard file-like object.
            while True:
                chunk = self.raw.read(chunk_size)
                if not chunk:
                    break
                yield chunk

        self._content_consumed = True

    if self._content_consumed and isinstance(self._content, bool):
        raise StreamConsumedError()
    elif chunk_size is not None and not isinstance(chunk_size, int):  # type: ignore[reportUnnecessaryIsInstance]  # runtime guard for untyped callers
        raise TypeError(
            f"chunk_size must be an int, it is instead a {type(chunk_size)}."
        )

    if self._content_consumed:
        # simulate reading small chunks of the content
        content = cast(bytes, self._content)
        chunks = iter_slices(content, chunk_size)
    else:
        chunks = generate()

    if decode_unicode:
        chunks = stream_decode_response_unicode(chunks, self)

    return chunks


def iter_lines(
    self,
    chunk_size: int = ITER_CHUNK_SIZE,
    decode_unicode: bool = False,
    delimiter: str | bytes | None = None,
) -> Iterator[str | bytes]:
    """(docstring 생략) .. note:: This method is not reentrant safe."""

    pending: str | bytes | None = None

    for chunk in self.iter_content(
        chunk_size=chunk_size, decode_unicode=decode_unicode
    ):
        if pending is not None:
            # TODO: remove cast after iter_lines rewrite
            chunk = cast("str | bytes", pending + chunk)  # type: ignore[operator]

        if delimiter:
            lines = chunk.split(delimiter)  # type: ignore[arg-type]
        else:
            lines = chunk.splitlines()

        if lines and lines[-1] and chunk and lines[-1][-1] == chunk[-1]:
            pending = lines.pop()
        else:
            pending = None

        yield from lines

    if pending is not None:
        yield pending
