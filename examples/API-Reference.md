---
title: API Reference
tags: [api, reference]
created: 2025-11-18
---

# API Reference

## Gemini File Search API 엔드포인트

### 1. File Search Store 관리

#### Store 생성

**엔드포인트:**
```
POST https://generativelanguage.googleapis.com/v1beta/fileSearchStores?key={API_KEY}
```

**요청 본문:**
```json
{
  "displayName": "MyStore"
}
```

**응답:**
```json
{
  "name": "fileSearchStores/abc123",
  "displayName": "MyStore",
  "createTime": "2025-11-18T12:00:00Z",
  "updateTime": "2025-11-18T12:00:00Z"
}
```

#### Store 삭제

**엔드포인트:**
```
DELETE https://generativelanguage.googleapis.com/v1beta/fileSearchStores/{storeName}?key={API_KEY}&force=true
```

**파라미터:**
- `force`: 비어있지 않은 Store도 강제 삭제

### 2. Files API

#### 파일 업로드 (Multipart)

**엔드포인트:**
```
POST https://generativelanguage.googleapis.com/upload/v1beta/files?key={API_KEY}
```

**요청 헤더:**
```
Content-Type: multipart/related; boundary=WebKitFormBoundary123
X-Goog-Upload-Protocol: multipart
```

**요청 본문 (Multipart/Related):**
```
--WebKitFormBoundary123
Content-Type: application/json; charset=UTF-8

{
  "file": {
    "displayName": "document.md"
  }
}
--WebKitFormBoundary123
Content-Type: text/markdown

# Document Content
This is the actual file content...
--WebKitFormBoundary123--
```

**응답:**
```json
{
  "file": {
    "name": "files/xyz789",
    "displayName": "document.md",
    "mimeType": "text/markdown",
    "sizeBytes": "1234",
    "createTime": "2025-11-18T12:00:00Z",
    "updateTime": "2025-11-18T12:00:00Z",
    "expirationTime": "2025-11-20T12:00:00Z",
    "sha256Hash": "...",
    "uri": "https://generativelanguage.googleapis.com/v1beta/files/xyz789",
    "state": "ACTIVE"
  }
}
```

#### 파일 삭제

**엔드포인트:**
```
DELETE https://generativelanguage.googleapis.com/v1beta/files/{fileName}?key={API_KEY}
```

### 3. Store에 파일 추가

**엔드포인트:**
```
POST https://generativelanguage.googleapis.com/v1beta/{storeName}/files/{fileName}?key={API_KEY}
```

**요청 본문:**
```json
{}
```

**응답:**
```json
{
  "name": "fileSearchStores/abc123/files/xyz789"
}
```

### 4. GenerateContent with File Search

**엔드포인트:**
```
POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={API_KEY}
```

**요청 본문:**
```json
{
  "contents": [
    {
      "parts": [
        {
          "text": "질문 내용"
        }
      ]
    }
  ],
  "tools": [
    {
      "fileSearch": {
        "fileSearchStoreNames": [
          "fileSearchStores/abc123"
        ]
      }
    }
  ],
  "generationConfig": {
    "temperature": 0.7,
    "topK": 40,
    "topP": 0.95,
    "maxOutputTokens": 2048
  }
}
```

**응답:**
```json
{
  "candidates": [
    {
      "content": {
        "parts": [
          {
            "text": "답변 내용..."
          }
        ],
        "role": "model"
      },
      "finishReason": "STOP",
      "index": 0,
      "safetyRatings": [...]
    }
  ],
  "usageMetadata": {
    "promptTokenCount": 100,
    "candidatesTokenCount": 200,
    "totalTokenCount": 300
  }
}
```

## JavaScript 템플릿 함수 API

### 유틸리티 함수

#### `getVaultMarkdownFiles(limit)`

볼트 내 마크다운 파일을 가져옵니다.

**파라미터:**
- `limit`: 최대 파일 개수 (기본값: 30)

**반환값:**
- `TFile[]`: 파일 배열 (수정 시간 기준 정렬)

**예제:**
```javascript
const files = getVaultMarkdownFiles(20);
// 최근 수정된 20개 파일 반환
```

#### `readFileContent(file)`

파일 내용을 읽습니다.

**파라미터:**
- `file`: TFile 객체

**반환값:**
- `Promise<string | null>`: 파일 내용 또는 null

**예제:**
```javascript
const content = await readFileContent(file);
```

#### `removeFrontmatter(content)`

YAML Frontmatter를 제거합니다.

**파라미터:**
- `content`: 파일 내용

**반환값:**
- `string`: Frontmatter가 제거된 내용

**예제:**
```javascript
const clean = removeFrontmatter(content);
```

### File Search API 함수

#### `createFileSearchStore(displayName)`

File Search Store를 생성합니다.

**파라미터:**
- `displayName`: Store 이름

**반환값:**
- `Promise<Object>`: Store 정보

**예제:**
```javascript
const store = await createFileSearchStore('MyVault');
// { name: "fileSearchStores/abc123", ... }
```

#### `uploadFileToGemini(fileName, content, mimeType)`

Gemini Files API로 파일을 업로드합니다.

**파라미터:**
- `fileName`: 파일 이름
- `content`: 파일 내용
- `mimeType`: MIME 타입 (기본값: "text/markdown")

**반환값:**
- `Promise<Object>`: 업로드된 파일 정보

**예제:**
```javascript
const result = await uploadFileToGemini(
    'document.md',
    'Content here',
    'text/markdown'
);
// { file: { name: "files/xyz789", ... } }
```

#### `addFileToStore(storeName, fileName)`

업로드된 파일을 Store에 추가합니다.

**파라미터:**
- `storeName`: Store 이름 (예: "fileSearchStores/abc123")
- `fileName`: 파일 이름 (예: "files/xyz789")

**반환값:**
- `Promise<Object>`: 결과

**예제:**
```javascript
await addFileToStore(store.name, fileInfo.geminiFileName);
```

#### `deleteFileSearchStore(storeName)`

File Search Store를 삭제합니다.

**파라미터:**
- `storeName`: Store 이름

**반환값:**
- `Promise<void>`

**예제:**
```javascript
await deleteFileSearchStore('fileSearchStores/abc123');
```

#### `deleteGeminiFile(fileName)`

Gemini 파일을 삭제합니다.

**파라미터:**
- `fileName`: 파일 이름

**반환값:**
- `Promise<void>`

**예제:**
```javascript
await deleteGeminiFile('files/xyz789');
```

#### `fileSearchRAG(files, question)`

File Search RAG 메인 함수입니다.

**파라미터:**
- `files`: TFile[] - 검색할 파일 목록
- `question`: string - 사용자 질문

**반환값:**
- `Promise<string>`: AI 답변

**예제:**
```javascript
const answer = await fileSearchRAG(vaultFiles, 'What is this about?');
```

## Python FileSearchManager API

### 클래스 초기화

```python
from file_search_manager import FileSearchManager

manager = FileSearchManager(api_key='YOUR_API_KEY')
```

### 메소드

#### `create_store(display_name)`

Store를 생성합니다.

```python
store = manager.create_store('MyVault')
# {'name': 'fileSearchStores/abc123', ...}
```

#### `list_stores(page_size=20)`

모든 Store 목록을 조회합니다.

```python
stores = manager.list_stores(page_size=10)
# [{'name': '...', ...}, ...]
```

#### `delete_store(store_name, force=True)`

Store를 삭제합니다.

```python
manager.delete_store('fileSearchStores/abc123', force=True)
```

#### `upload_file(file_path, store_name, mime_type=None, poll_interval=5000)`

파일을 업로드합니다.

```python
operation = manager.upload_file(
    file_path='./document.md',
    store_name='fileSearchStores/abc123',
    mime_type='text/markdown'
)
```

#### `list_documents(store_name)`

Store 내 문서 목록을 조회합니다.

```python
docs = manager.list_documents('fileSearchStores/abc123')
# [{'name': '...', ...}, ...]
```

#### `delete_document(document_name, force=True)`

문서를 삭제합니다.

```python
manager.delete_document('fileSearchStores/abc123/documents/xyz', force=True)
```

#### `search(query, store_names, model='gemini-2.5-flash')`

File Search를 사용하여 검색합니다.

```python
answer = manager.search(
    query='What is this about?',
    store_names='fileSearchStores/abc123',
    model='gemini-1.5-flash'
)
# "답변 텍스트..."
```

#### `get_store_info(store_name)`

Store 정보를 조회합니다.

```python
info = manager.get_store_info('fileSearchStores/abc123')
# {
#     'store_name': '...',
#     'document_count': 5,
#     'documents': [...]
# }
```

## 오류 코드

### HTTP 상태 코드

- `200 OK`: 성공
- `400 Bad Request`: 잘못된 요청
- `401 Unauthorized`: 인증 실패 (API 키 확인)
- `403 Forbidden`: 권한 없음
- `404 Not Found`: 리소스를 찾을 수 없음
- `429 Too Many Requests`: 레이트 리밋 초과
- `500 Internal Server Error`: 서버 오류

### 일반적인 오류 메시지

#### "질문이 입력되지 않았습니다"
사용자가 질문을 입력하지 않았습니다.

#### "볼트에 다른 마크다운 파일이 없습니다"
검색할 파일이 없습니다. 최소 2개 이상의 마크다운 파일이 필요합니다.

#### "업로드된 파일이 없습니다"
모든 파일이 50자 미만이거나 업로드에 실패했습니다.

#### "File Search RAG 실행 실패"
답변 생성에 실패했습니다. API 키와 네트워크를 확인하세요.

## 레이트 리밋

Gemini API 무료 티어 제한:
- **분당 요청**: 15 RPM
- **일일 요청**: 1,500 RPD
- **분당 토큰**: 1M TPM
- **일일 토큰**: 1.5M TPD

템플릿의 대기 시간으로 레이트 리밋을 방지합니다.
