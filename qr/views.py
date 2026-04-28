import base64
import re
import struct
import zlib

import qrcode

from django.http import HttpResponse
from django.shortcuts import render


def sanitize_filename(filename: str) -> str:
    cleaned = re.sub(r'[^A-Za-z0-9_-]+', '_', filename).strip('_')
    return cleaned or 'qrcode'


def png_chunk(chunk_type: bytes, data: bytes) -> bytes:
    return (
        struct.pack("!I", len(data))
        + chunk_type
        + data
        + struct.pack("!I", zlib.crc32(chunk_type + data) & 0xFFFFFFFF)
    )


def build_png(width: int, height: int, rgb_rows: list[bytes]) -> bytes:
    header = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack("!IIBBBBB", width, height, 8, 2, 0, 0, 0)
    raw_image = b"".join(b"\x00" + row for row in rgb_rows)
    compressed = zlib.compress(raw_image, level=9)
    return header + png_chunk(b"IHDR", ihdr) + png_chunk(b"IDAT", compressed) + png_chunk(b"IEND", b"")


def build_qr_png(payload: str, scale: int = 10, border: int = 4) -> bytes:
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=1,
        border=border,
    )
    qr.add_data(payload)
    qr.make(fit=True)
    matrix = qr.get_matrix()

    white = b"\xff\xff\xff"
    black = b"\x00\x00\x00"
    rows = []

    for row in matrix:
        expanded = b"".join((black if cell else white) * scale for cell in row)
        for _ in range(scale):
            rows.append(expanded)

    width = len(matrix[0]) * scale
    height = len(matrix) * scale
    return build_png(width, height, rows)


def home(request):
    context = {
        'data_value': '',
        'image_name': 'mon_qrcode',
    }

    if request.method == 'POST':
        data_value = request.POST.get('data', '').strip()
        image_name = request.POST.get('image_name', '').strip() or 'mon_qrcode'

        context.update(
            {
                'data_value': data_value,
                'image_name': image_name,
            }
        )

        if data_value:
            png_content = build_qr_png(data_value)
            context['png_preview'] = base64.b64encode(png_content).decode('ascii')
            context['download_name'] = f"{sanitize_filename(image_name)}.png"
        else:
            context['error_message'] = 'Veuillez renseigner les donnees a encoder.'

    return render(request, 'qr/index.html', context)


def download_qr(request):
    if request.method != 'POST':
        return render(request, 'qr/index.html', {'image_name': 'mon_qrcode'})

    data_value = request.POST.get('data', '').strip()
    image_name = request.POST.get('image_name', '').strip() or 'mon_qrcode'

    if not data_value:
        return render(
            request,
            'qr/index.html',
            {
                'data_value': data_value,
                'image_name': image_name,
                'error_message': 'Veuillez renseigner les donnees a encoder avant le telechargement.',
            },
        )

    png_content = build_qr_png(data_value)
    filename = f"{sanitize_filename(image_name)}.png"

    response = HttpResponse(png_content, content_type='image/png')
    response['Content-Disposition'] = f'attachment; filename="{filename}"'
    return response
