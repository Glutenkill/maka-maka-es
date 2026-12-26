"""Normaliza mensajes: quita los tokens 0x15 (』⏎※『) y 0xDB (』⏎) que cruzan mensajes."""
def normalize(chunk_msgs):
    out=[]; carry=b''
    for h in chunk_msgs:
        h=carry+h; carry=b''
        if h.endswith(b'\x15'): h=h[:-1]+b'\x25\x00'; carry=b'\x23\x24'
        elif h.endswith(b'\xdb'): h=h[:-1]+b'\x25\x00'
        h=h.replace(b'\x15',b'\x25\x00\x23\x24') if b'\x15' in h[:-1] else h
        out.append(h)
    return out
