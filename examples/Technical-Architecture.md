---
title: Technical Architecture
tags: [architecture, technical]
created: 2025-11-18
---

# Technical Architecture

## 시스템 아키텍처

### File Search RAG 파이프라인

1. **파일 수집 단계**
   - Obsidian Vault에서 마크다운 파일 수집
   - 수정 시간 기준으로 정렬
   - Frontmatter 제거 및 전처리

2. **File Search Store 생성**
   - 임시 File Search Store 생성
   - 고유한 이름으로 식별 (예: `ObsidianVault_1234567890`)

3. **파일 업로드 단계**
   - Gemini Files API에 각 파일 업로드 (multipart/related)
   - 업로드된 파일을 File Search Store에 추가
   - 레이트 리밋 방지를 위한 대기 시간 적용

4. **검색 단계**
   - 사용자 질문을 File Search 도구로 전달
   - File Search Store 내에서 관련 문서 자동 검색
   - 시맨틱 검색으로 최적의 컨텍스트 찾기

5. **생성 단계**
   - 검색된 컨텍스트와 질문 결합
   - Gemini API로 답변 생성
   - 출처 정보 포함

6. **정리 단계**
   - File Search Store 삭제
   - 업로드된 모든 파일 삭제
   - 리소스 완전 정리

## API 통합

### Gemini File Search API

```javascript
// 1. Store 생성
POST /v1beta/fileSearchStores
Body: { displayName: "StoreName" }
Response: { name: "fileSearchStores/xxx", ... }

// 2. 파일 업로드 (Multipart)
POST /upload/v1beta/files
Headers: {
    'Content-Type': 'multipart/related; boundary=xxx',
    'X-Goog-Upload-Protocol': 'multipart'
}
Body: multipart/related with metadata + file data
Response: { file: { name: "files/xxx", ... } }

// 3. Store에 파일 추가
POST /v1beta/fileSearchStores/{store}/files/{file}
Response: { ... }

// 4. File Search로 질문
POST /v1beta/models/{model}:generateContent
Body: {
    contents: [...],
    tools: [{
        fileSearch: {
            fileSearchStoreNames: ["fileSearchStores/xxx"]
        }
    }]
}

// 5. Store 삭제
DELETE /v1beta/fileSearchStores/{store}?force=true

// 6. 파일 삭제
DELETE /v1beta/files/{file}
```

## 데이터 플로우

```
Vault Files → Read → Clean → Upload to Gemini Files API
                                         ↓
                        File Search Store ← Add Files
                                         ↓
User Question → Generate Content with File Search Tool
                                         ↓
                      Search Store → Find Relevant Docs
                                         ↓
                      Context + Question → Gemini API
                                         ↓
                                    Answer → Display
                                         ↓
                  Cleanup (Delete Store & Files)
```

## Multipart Upload 구현

Obsidian Templater에서 JavaScript로 multipart/related 형식을 직접 구성:

```javascript
function createMultipartBody(fileName, content, mimeType) {
    const boundary = '----WebKitFormBoundary' + Math.random().toString(36).substring(2);

    // Part 1: Metadata (JSON)
    const metadataPart =
        `\r\n--${boundary}\r\n` +
        'Content-Type: application/json; charset=UTF-8\r\n\r\n' +
        JSON.stringify({
            file: { displayName: fileName }
        });

    // Part 2: File Data
    const filePart =
        `\r\n--${boundary}\r\n` +
        `Content-Type: ${mimeType}\r\n\r\n` +
        content;

    // Close boundary
    const body = metadataPart + filePart + `\r\n--${boundary}--`;

    return { body, boundary };
}
```

## 레이트 리밋 관리

### 대기 시간 전략

```javascript
// 파일 업로드 후
await new Promise(resolve => setTimeout(resolve, 500));

// Store에 파일 추가 후
await new Promise(resolve => setTimeout(resolve, 300));

// 파일 삭제 후
await new Promise(resolve => setTimeout(resolve, 200));
```

### 에러 처리

```javascript
try {
    // API 호출
} catch (error) {
    console.error('오류 발생:', error);
    // 계속 진행 (다른 파일 처리)
}
```

## 성능 최적화

- **파일 개수 제한**: 사용자가 선택 (10/20/30/전체)
- **파일 크기 필터링**: 50자 미만 파일 제외
- **병렬 처리 없음**: 레이트 리밋 방지를 위해 순차 처리
- **자동 정리**: finally 블록으로 확실한 리소스 해제

## 보안 고려사항

1. **API 키 관리**
   - 하드코딩 대신 환경 변수 사용 권장
   - 공개 저장소에 커밋 금지

2. **데이터 보호**
   - 업로드된 파일은 사용 후 즉시 삭제
   - Store도 자동으로 삭제하여 데이터 잔류 방지

3. **에러 로깅**
   - 민감한 정보는 콘솔 로그에서 제외
   - 에러 메시지만 사용자에게 표시

## 확장 가능성

### 향후 개선 사항

1. **파일 캐싱**
   - 동일한 파일을 재사용하여 업로드 횟수 감소
   - Store를 일정 시간 유지

2. **벡터 DB 통합**
   - 로컬 벡터 데이터베이스 추가
   - Gemini File Search와 하이브리드 검색

3. **멀티모달 지원**
   - 이미지, PDF 등 다양한 파일 형식
   - OCR 통합

4. **스트리밍 응답**
   - 실시간으로 답변 표시
   - 사용자 경험 개선
