from django.test import TestCase
from django.urls import reverse


class QRViewsTests(TestCase):
    def test_home_page_loads(self):
        response = self.client.get(reverse('home'))

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Creer un QR code')

    def test_qr_preview_is_generated(self):
        response = self.client.post(
            reverse('home'),
            {
                'data': 'https://example.com',
                'image_name': 'test_qr',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertContains(response, 'Apercu disponible')
        self.assertContains(response, 'test_qr.png')

    def test_download_returns_png_file(self):
        response = self.client.post(
            reverse('download_qr'),
            {
                'data': 'Bonjour',
                'image_name': 'mon_fichier',
            },
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response['Content-Type'], 'image/png')
        self.assertIn('mon_fichier.png', response['Content-Disposition'])
