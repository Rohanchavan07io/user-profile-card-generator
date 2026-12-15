
import unittest

from app import create_app, is_safe_image_url, validate_profile_payload

VALID_PAYLOAD = {
    "name": "Rohan",
    "bio": "Third-year IT student passionate about software development.",
    "image_url": "https://example.com/profile.jpg",
}


class ProfileValidationTests(unittest.TestCase):
    def test_valid_payload(self):
        result = validate_profile_payload(VALID_PAYLOAD)
        self.assertTrue(result["valid"])

    def test_empty_name(self):
        for name in ("", "   ", "\t\n"):
            result = validate_profile_payload({**VALID_PAYLOAD, "name": name})
            self.assertFalse(result["valid"])
            self.assertEqual(result["field"], "name")

    def test_empty_bio(self):
        for bio in ("", "   ", "\n"):
            result = validate_profile_payload({**VALID_PAYLOAD, "bio": bio})
            self.assertFalse(result["valid"])
            self.assertEqual(result["field"], "bio")

    def test_non_string_inputs(self):
        self.assertFalse(validate_profile_payload(["invalid"])["valid"])
        self.assertFalse(validate_profile_payload({**VALID_PAYLOAD, "name": 123})["valid"])
        self.assertFalse(validate_profile_payload({**VALID_PAYLOAD, "bio": None})["valid"])

    def test_max_lengths(self):
        self.assertTrue(validate_profile_payload({**VALID_PAYLOAD, "name": "A" * 50})["valid"])
        self.assertFalse(validate_profile_payload({**VALID_PAYLOAD, "name": "A" * 51})["valid"])
        self.assertTrue(validate_profile_payload({**VALID_PAYLOAD, "bio": "B" * 300})["valid"])
        self.assertFalse(validate_profile_payload({**VALID_PAYLOAD, "bio": "B" * 301})["valid"])

    def test_invalid_image_urls(self):
        for url in ("javascript:alert(1)", "data:image/png,abc", "ftp://example.com/photo.jpg", "not-a-url"):
            self.assertFalse(is_safe_image_url(url))


class FlaskEndpointTests(unittest.TestCase):
    def setUp(self):
        self.app = create_app()
        self.app.config["TESTING"] = True
        self.client = self.app.test_client()

    def test_homepage_returns_200(self):
        response = self.client.get("/")
        self.assertEqual(response.status_code, 200)

    def test_valid_profile_returns_200(self):
        response = self.client.post("/profile", json=VALID_PAYLOAD)
        self.assertEqual(response.status_code, 200)
        data = response.get_json()
        self.assertTrue(data["success"])
        self.assertEqual(data["profile"]["name"], "Rohan")

    def test_empty_name_returns_400(self):
        payload = {**VALID_PAYLOAD, "name": "   "}
        response = self.client.post("/profile", json=payload)
        self.assertEqual(response.status_code, 400)
        self.assertFalse(response.get_json()["success"])

    def test_invalid_content_type_returns_400(self):
        response = self.client.post(
            "/profile",
            data="name=Rohan",
            content_type="text/plain"
        )
        self.assertEqual(response.status_code, 400)

    def test_malformed_json_returns_400(self):
        response = self.client.post(
            "/profile",
            data='{"name":',
            content_type="application/json"
        )
        self.assertEqual(response.status_code, 400)


if __name__ == "__main__":
    unittest.main()
