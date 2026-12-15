# User Profile Card Generator

**Internship:** VirtualWorks – Full Stack Development  
**Task:** 02

## 1. Project Overview

The **User Profile Card Generator** is a responsive full-stack web application that lets users enter their full name, biography, and profile image URL to generate a clean, professional profile card dynamically without reloading the page.

Form submissions are sent asynchronously as JSON using the browser Fetch API to `POST /profile`, validated on the server, and rendered safely in the browser using DOM text bindings.

## 2. Features

- **Profile Creation Form**: Full Name input (`max 50` chars), Bio textarea (`max 300` chars), and Profile Image URL input (`max 2048` chars) with live character counters.
- **Asynchronous Submission**: Sends `POST /profile` JSON requests via Fetch API without any page reload.
- **Server-Side Validation**: Rejects missing, whitespace-only, non-string, oversized, or non-HTTP/HTTPS image URLs with structured HTTP `400` JSON errors.
- **Safe DOM Rendering**: Uses safe text bindings (`textContent` / React JSX escaping) instead of unsafe `innerHTML`, restricts image sources to `http:` / `https:`, and provides an initials fallback when an image URL fails to load.
- **Responsive Layout**: Adapts smoothly across desktop and mobile viewports with accessible labels and keyboard focus states.

## 3. Technology Stack

| Component | Technology |
|---|---|
| Frontend | HTML5, CSS3, JavaScript (plus React/Vite preview runtime) |
| Backend | Python Flask (`app.py`) / Express preview server (`server.ts`) |
| API Communication | Fetch API |
| Data Format | JSON |

## 4. Project Folder Structure

```text
profile-card-generator/
├── app.py                  # Flask backend application & server-side validation
├── requirements.txt        # Python dependencies
├── README.md               # Project documentation
├── .gitignore
├── templates/
│   └── index.html          # Flask HTML template
├── static/
│   ├── style.css           # Responsive stylesheet
│   └── script.js           # Fetch API submission & safe DOM rendering
├── tests/
│   └── test_app.py         # Python validation unit tests
└── docs/
    └── screenshot.png      # Application screenshot
```

## 5. Installation Instructions

1. Clone the repository and enter the project directory:
   ```bash
   git clone <your-repo-url>
   cd profile-card-generator
   ```
2. Create and activate a Python virtual environment:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate   # On Windows: .venv\Scripts\activate
   ```
3. Install Python dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## 6. How to Run the Flask Application

Start the Flask development server:

```bash
python3 app.py
```

Open `http://127.0.0.1:5000` in your browser.

*(Note: For Node/Vite preview environments, `npm install && npm run dev` runs the matching Express + Vite application on port `3000`.)*

## 7. API Endpoint Documentation

| Property | Details |
|---|---|
| Endpoint | `/profile` |
| Method | `POST` |
| Request Content-Type | `application/json` |
| Success Status | `200 OK` |
| Validation Error Status | `400 Bad Request` |
| Server Error Status | `500 Internal Server Error` |

### Validation Rules

- **`name`**: Required, string, non-empty after trimming whitespace, maximum `50` characters.
- **`bio`**: Required, string, non-empty after trimming whitespace, maximum `300` characters.
- **`image_url`**: Required, string, valid `http://` or `https://` URL, maximum `2048` characters.

## 8. Sample API Request and Response

### Request

```json
{
  "name": "Rohan",
  "bio": "Third-year IT student passionate about software development.",
  "image_url": "https://example.com/profile.jpg"
}
```

### Success Response (`200 OK`)

```json
{
  "success": true,
  "message": "Profile created successfully",
  "profile": {
    "name": "Rohan",
    "bio": "Third-year IT student passionate about software development.",
    "image_url": "https://example.com/profile.jpg"
  }
}
```

### Validation Error Response (`400 Bad Request`)

```json
{
  "success": false,
  "field": "image_url",
  "message": "Profile image URL must be a valid HTTP or HTTPS URL (e.g., https://example.com/photo.jpg).",
  "errors": {
    "image_url": "Profile image URL must be a valid HTTP or HTTPS URL (e.g., https://example.com/photo.jpg)."
  }
}
```

## 9. Application Screenshot

![User Profile Card Generator Screenshot](docs/screenshot.png)

## 10. Testing Information

Run the automated Python validation test suite:

```bash
python3 -m unittest discover -s tests -v
```

Run the TypeScript validation test suite:

```bash
npx --yes tsx --test src/lib/validation.test.ts
```

### Verified Test Cases

- Valid name, bio, and HTTPS image URL returns HTTP `200` and renders card without page reload.
- Empty or whitespace-only name, bio, or image URL returns HTTP `400`.
- Non-string inputs or malformed JSON returns HTTP `400`.
- Name exceeding `50` characters or bio exceeding `300` characters returns HTTP `400`.
- Invalid URLs (`javascript:`, `data:`, `ftp://`, malformed hosts) return HTTP `400`.
- Broken image URL renders initials fallback without a broken image icon.
- Network failures display a clear user-facing error alert.
