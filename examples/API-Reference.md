---
title: API Reference
tags: [api, reference]
created: 2025-11-18
---

# API Reference

## Gemini API 엔드포인트

### GenerateContent API

콘텐츠 생성을 위한 기본 API입니다.

**엔드포인트:**
```
POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent
```

**요청 파라미터:**
- `contents`: 프롬프트 내용
- `generationConfig`: 생성 설정
  - `temperature`: 0.0-1.0 (창의성)
  - `topK`: 샘플링 토큰 수
  - `topP`: 누적 확률
  - `maxOutputTokens`: 최대 출력 토큰

**예제:**
```json
{
  "contents": [
    {
      "parts": [
        {"text": "질문을 입력하세요"}
      ]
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

### Semantic Retrieval API

고급 검색 및 RAG를 위한 API입니다.

#### 1. 코퍼스 생성

**엔드포인트:**
```
POST https://generativelanguage.googleapis.com/v1beta/corpora
```

**요청 본문:**
```json
{
  "displayName": "코퍼스 이름"
}
```

**응답:**
```json
{
  "name": "corpora/corpus-id"
}
```

#### 2. 문서 생성

**엔드포인트:**
```
POST https://generativelanguage.googleapis.com/v1beta/{corpus}/documents
```

**요청 본문:**
```json
{
  "displayName": "문서 이름",
  "chunks": [
    {
      "data": {"stringValue": "문서 내용"},
      "customMetadata": [
        {"key": "file_path", "stringValue": "/path/to/file"}
      ]
    }
  ]
}
```

#### 3. 코퍼스 쿼리

**엔드포인트:**
```
POST https://generativelanguage.googleapis.com/v1beta/{corpus}:query
```

**요청 본문:**
```json
{
  "query": "검색 질문",
  "resultsCount": 5
}
```

**응답:**
```json
{
  "relevantChunks": [
    {
      "chunkRelevanceScore": 0.95,
      "chunk": {
        "data": {"stringValue": "관련 내용"},
        "customMetadata": [...]
      }
    }
  ]
}
```

#### 4. 코퍼스 삭제

**엔드포인트:**
```
DELETE https://generativelanguage.googleapis.com/v1beta/{corpus}
```

## 템플릿 함수 API

### 유틸리티 함수

#### `getVaultMarkdownFiles()`
볼트 내 모든 마크다운 파일을 가져옵니다.

**반환값:** `TFile[]`

#### `readFileContent(file)`
파일 내용을 읽습니다.

**파라미터:**
- `file`: TFile 객체

**반환값:** `string | null`

#### `removeFrontmatter(content)`
Frontmatter를 제거합니다.

**파라미터:**
- `content`: 파일 내용

**반환값:** `string`

### RAG 함수

#### `semanticRetrievalRAG(files, question)`
Semantic Retrieval API를 사용한 RAG입니다.

**파라미터:**
- `files`: TFile[] - 검색할 파일 목록
- `question`: string - 사용자 질문

**반환값:** `Promise<string>` - AI 답변

#### `contextGroundingRAG(files, question)`
Context Grounding 방식의 간단한 RAG입니다.

**파라미터:**
- `files`: TFile[] - 검색할 파일 목록
- `question`: string - 사용자 질문

**반환값:** `Promise<string>` - AI 답변

### 코퍼스 관리 함수

#### `createCorpus(corpusName)`
새 코퍼스를 생성합니다.

**파라미터:**
- `corpusName`: string - 코퍼스 이름

**반환값:** `Promise<string>` - 코퍼스 ID

#### `createDocumentWithChunks(corpusName, documentName, chunks)`
문서와 청크를 코퍼스에 추가합니다.

**파라미터:**
- `corpusName`: string - 코퍼스 ID
- `documentName`: string - 문서 이름
- `chunks`: Chunk[] - 청크 배열

**반환값:** `Promise<object>` - 문서 정보

#### `queryCorpus(corpusName, query, resultsCount)`
코퍼스를 쿼리합니다.

**파라미터:**
- `corpusName`: string - 코퍼스 ID
- `query`: string - 검색 질문
- `resultsCount`: number - 반환할 결과 수 (기본값: 5)

**반환값:** `Promise<RelevantChunk[]>` - 관련 청크 목록

#### `deleteCorpus(corpusName)`
코퍼스를 삭제합니다.

**파라미터:**
- `corpusName`: string - 코퍼스 ID

**반환값:** `Promise<void>`

## 오류 코드

### API 오류

- `400 Bad Request`: 잘못된 요청 파라미터
- `401 Unauthorized`: 유효하지 않은 API 키
- `403 Forbidden`: 권한 없음
- `404 Not Found`: 리소스를 찾을 수 없음
- `429 Too Many Requests`: API 할당량 초과
- `500 Internal Server Error`: 서버 오류

### 템플릿 오류

- `"질문이 입력되지 않았습니다"`: 사용자가 질문을 입력하지 않음
- `"볼트에 다른 마크다운 파일이 없습니다"`: 검색할 파일이 없음
- `"관련 정보를 찾을 수 없습니다"`: 질문과 관련된 내용이 없음
- `"RAG 실행 실패"`: 답변 생성 실패
