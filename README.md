# Intelli Doc Archive

A web-based document storage system with manual tagging and tag-based search capabilities.

## Features

- **Document Upload**: Support for PDF, Word, Images, TXT, and Excel files
- **Manual Tagging**: Add custom tags to documents during upload or edit them later
- **Tag-Based Filtering**: Filter documents by clicking on tags in the left pane
- **Tag Management**: View all unique tags, edit document tags inline
- **Document Management**: Upload, view, and delete documents with metadata
- **Responsive Layout**: Upload pane on top, tags on left, documents table on right
- **Alternating Row Colors**: Document table displays with alternating gray backgrounds
- **Tag Highlighting**: Selected tags are highlighted in blue for visual feedback

## Technology Stack

- **Backend**: FastAPI (Python)
- **Frontend**: React with Vite
- **Database**: SQLite (development), PostgreSQL (production)
- **Storage**: Local filesystem (development), AWS S3 (production)
- **OCR**: Tesseract (planned)
- **Containerization**: Docker Compose

## Prerequisites

- Docker and Docker Compose
- Python 3.11+ (for local development without Docker)
- Node.js 18+ (for local development without Docker)
- AWS Account with S3 access

## Quick Start with Docker

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd intelli_doc_archive
   ```

2. **Configure environment variables**
   
   Copy the example environment files:
   ```bash
   cp backend/.env.example backend/.env
   cp frontend/.env.example frontend/.env
   ```

   Edit `backend/.env` and add your AWS credentials:
   ```env
   AWS_ACCESS_KEY_ID=your_aws_access_key_id
   AWS_SECRET_ACCESS_KEY=your_aws_secret_access_key
   AWS_S3_BUCKET=your-s3-bucket-name
   AWS_REGION=us-east-1
   ```

3. **Create AWS S3 Bucket**
   
   Log into your AWS Console and create an S3 bucket, or use the AWS CLI:
   ```bash
   aws s3 mb s3://your-bucket-name --region us-east-1
   ```

4. **Start the application**
   ```bash
   docker-compose up --build
   ```

5. **Access the application**
   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API Documentation: http://localhost:8000/docs

## Local Development (Without Docker)

### Backend Setup

1. **Navigate to backend directory**
   ```bash
   cd backend
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Edit `.env` with your configuration.

5. **Start PostgreSQL**
   ```bash
   docker run -d --name postgres -p 5432:5432 \
     -e POSTGRES_USER=postgres \
     -e POSTGRES_PASSWORD=postgres \
     -e POSTGRES_DB=intelli_doc_archive \
     postgres:15-alpine
   ```

6. **Run the backend**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

### Frontend Setup

1. **Navigate to frontend directory**
   ```bash
   cd frontend
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```

4. **Start the frontend**
   ```bash
   npm run dev
   ```

## AWS S3 Setup

### Create IAM User

1. Go to AWS IAM Console
2. Create a new user with programmatic access
3. Attach the following policy (replace `your-bucket-name`):

```json
{
  "Version": "2012-10-17",
  "Statement": [
    {
      "Effect": "Allow",
      "Action": [
        "s3:PutObject",
        "s3:GetObject",
        "s3:DeleteObject",
        "s3:ListBucket"
      ],
      "Resource": [
        "arn:aws:s3:::your-bucket-name",
        "arn:aws:s3:::your-bucket-name/*"
      ]
    }
  ]
}
```

4. Save the Access Key ID and Secret Access Key

### Create S3 Bucket

1. Go to AWS S3 Console
2. Create a new bucket
3. Note the bucket name and region
4. Update your `.env` file with these values

## Project Structure

```
intelli_doc_archive/
├── backend/
│   ├── app/
│   │   ├── api/          # API routes
│   │   ├── core/         # Configuration and database
│   │   ├── models/       # Database models
│   │   └── services/     # Business logic
│   ├── Dockerfile
│   ├── requirements.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/   # React components
│   │   ├── App.jsx
│   │   └── main.jsx
│   ├── Dockerfile
│   ├── package.json
│   └── .env.example
├── docker-compose.yml
└── README.md
```

## API Endpoints

### Health Check
- `GET /` - API information
- `GET /health` - Health check

### Document Upload
- `POST /api/documents/upload` - Single file upload with optional tags

### Document Management
- `GET /api/documents/` - List all documents (with optional limit parameter)
- `GET /api/documents/{id}` - Get document metadata
- `DELETE /api/documents/{id}` - Delete a document

### Tag Management
- `GET /api/documents/tags/all` - Get all unique tags across all documents
- `GET /api/documents/by-tag/{tag}` - Filter documents by a single tag
- `PUT /api/documents/{id}/tags` - Update document tags
## Development Status

This project is currently in active development. The following has been completed:

- ✅ FastAPI project structure
- ✅ SQLite database configuration (for development)
- ✅ React frontend with Vite
- ✅ Document upload API with tag support
- ✅ Document listing and deletion
- ✅ Tag management (add, edit, filter by tags)
- ✅ Responsive UI layout with left tag pane and right document table
- ✅ Alternating row colors in document table
- ✅ Tag highlighting for selected tags
- ⏳ PostgreSQL database configuration (for production)
- ⏳ AWS S3 configuration (requires user credentials)
- ⏳ OCR and automatic tagging services
- ⏳ Document download functionality
- ⏳ Batch upload

## Troubleshooting

### Docker Issues

If containers fail to start:
```bash
docker-compose down
docker-compose up --build
```

### Database Connection Issues

Ensure PostgreSQL is running:
```bash
docker-compose ps postgres
```

### OCR Issues

Tesseract is included in the Docker image. For local development, install Tesseract:
- **Ubuntu/Debian**: `sudo apt-get install tesseract-ocr`
- **macOS**: `brew install tesseract`
- **Windows**: Download from [UB-Mannheim/tesseract](https://github.com/UB-Mannheim/tesseract/wiki)

## License

MIT License

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
