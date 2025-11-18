# Obsidian Templater - Gemini File Search RAG

Obsidian 볼트 내 파일들을 **Gemini File Search API**로 활용하여 질문에 답변하는 Templater 템플릿입니다.

## 주요 기능

- **Gemini File Search API 사용**: Google Gemini의 최신 File Search API를 활용한 고급 RAG
- **자동 파일 업로드**: 옵시디언 볼트의 마크다운 파일들을 자동으로 Gemini Files API에 업로드
- **File Search Store 관리**: 임시 스토어 생성, 파일 추가, 검색 후 자동 정리
- **지능형 검색**: File Search 도구를 사용하여 관련 문서를 정확하게 찾아 답변 생성
- **출처 명시**: 답변에 참고한 노트 정보 포함
- **다양한 출력 형식**: Callout 또는 Markdown 형식 선택 가능
- **처리 파일 개수 조절**: 최근 10/20/30개 또는 모든 파일 선택 가능

## 설치 방법

1. Obsidian에 [Templater](https://github.com/SilentVoid13/Templater) 플러그인 설치
2. `Template-08-Gemini-RAG.md` 파일을 Templater 템플릿 폴더에 복사
3. Templater 설정에서 템플릿 폴더 경로 지정

## 사용 방법

1. 옵시디언에서 새 노트를 생성하거나 기존 노트를 엽니다
2. Templater 명령 팔레트를 열고 (Ctrl/Cmd + P) "Template-08-Gemini-RAG" 템플릿을 선택
3. 다음 옵션들을 선택합니다:
   - **Gemini 모델**: `gemini-1.5-flash`, `gemini-1.5-pro`, `gemini-2.0-flash-exp` 중 선택
   - **출력 형식**: Callout 또는 Markdown
   - **처리 파일 개수**: 최근 10개/20개/30개/모든 파일
4. 질문을 입력합니다
5. 템플릿이 볼트 내 파일들을 Gemini에 업로드하고 File Search로 답변을 생성합니다

## File Search API 작동 방식

### 1. File Search Store 생성
템플릿이 실행되면 임시 File Search Store를 생성합니다.

### 2. 파일 업로드
옵시디언 볼트의 마크다운 파일들을 읽어서:
1. Frontmatter 제거
2. Gemini Files API에 multipart/related 형식으로 업로드
3. File Search Store에 추가

### 3. File Search 실행
업로드된 파일들을 대상으로 사용자 질문을 검색하여 관련 문서를 찾습니다.

### 4. 답변 생성
File Search 도구를 통해 찾은 관련 문서를 컨텍스트로 사용하여 Gemini API가 답변을 생성합니다.

### 5. 자동 정리
사용 후 File Search Store와 업로드된 모든 파일을 자동으로 삭제합니다.

## 기술적 세부사항

### Gemini File Search API

File Search API는 다음과 같은 엔드포인트를 사용합니다:

```javascript
// 1. Store 생성
POST https://generativelanguage.googleapis.com/v1beta/fileSearchStores

// 2. 파일 업로드
POST https://generativelanguage.googleapis.com/upload/v1beta/files

// 3. Store에 파일 추가
POST https://generativelanguage.googleapis.com/v1beta/{store}/files/{file}

// 4. File Search를 사용한 생성
POST https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent
// with tools: [{ fileSearch: { fileSearchStoreNames: [...] } }]

// 5. Store 삭제
DELETE https://generativelanguage.googleapis.com/v1beta/{store}?force=true

// 6. 파일 삭제
DELETE https://generativelanguage.googleapis.com/v1beta/{file}
```

### Multipart 파일 업로드

템플릿은 JavaScript에서 직접 multipart/related 형식을 구성하여 파일을 업로드합니다:

```javascript
const boundary = '----WebKitFormBoundary' + Math.random().toString(36).substring(2);

// 메타데이터 파트
const metadataPart =
    'Content-Type: application/json; charset=UTF-8\r\n\r\n' +
    JSON.stringify({ file: { displayName: fileName } });

// 파일 데이터 파트
const filePart =
    `Content-Type: text/markdown\r\n\r\n` + content;

// 요청 헤더
headers: {
    'Content-Type': `multipart/related; boundary=${boundary}`,
    'X-Goog-Upload-Protocol': 'multipart'
}
```

## Python 클래스 참고

`file_search_manager.py` 파일에는 Gemini File Search API를 쉽게 사용할 수 있는 Python 클래스가 포함되어 있습니다:

```python
from file_search_manager import FileSearchManager

# 초기화
manager = FileSearchManager(api_key='YOUR_API_KEY')

# Store 생성
store = manager.create_store('MyVault')

# 파일 업로드
manager.upload_file('document.md', store['name'])

# 검색
answer = manager.search('질문', store['name'])

# Store 삭제
manager.delete_store(store['name'])
```

## 출력 예시

### Callout 형식
```markdown
> [!ai]- 🔍 gemini-1.5-flash File Search 답변 (2025-11-18 14:30:00)
> **질문:** 프로젝트의 주요 아키텍처는 무엇인가요?
>
> **답변:**
> 이 프로젝트는 Gemini File Search API를 활용한 RAG 시스템입니다.
> (참고: Project-Overview.md, Technical-Architecture.md)
```

### Markdown 형식
```markdown
----
## 🔍 gemini-1.5-flash File Search 답변

**질문:** 프로젝트의 주요 아키텍처는 무엇인가요?

**답변 시각:** 2025-11-18 14:30:00

이 프로젝트는 Gemini File Search API를 활용한 RAG 시스템입니다.
(참고: Project-Overview.md, Technical-Architecture.md)

----
```

## API 키 설정

템플릿 파일의 8번째 줄에서 Gemini API 키를 설정할 수 있습니다:

```javascript
const GEMINI_API_KEY = "YOUR_API_KEY_HERE";
```

**보안 주의사항:**
- API 키를 공개 저장소에 커밋하지 마세요
- 환경 변수나 별도의 설정 파일을 사용하는 것을 권장합니다

## 주요 구성 요소

### JavaScript 함수 목록

- `getVaultMarkdownFiles(limit)`: 볼트 내 마크다운 파일 가져오기 (수정 시간 기준 정렬)
- `readFileContent(file)`: 파일 내용 읽기
- `removeFrontmatter(content)`: Frontmatter 제거
- `createFileSearchStore(displayName)`: File Search Store 생성
- `uploadFileToGemini(fileName, content, mimeType)`: Gemini Files API로 파일 업로드
- `addFileToStore(storeName, fileName)`: File을 Store에 추가
- `deleteFileSearchStore(storeName)`: Store 삭제
- `deleteGeminiFile(fileName)`: Gemini 파일 삭제
- `fileSearchRAG(files, question)`: File Search RAG 메인 함수
- `updateFileContent(file, question, response)`: 답변을 파일에 추가

## 문제 해결

### 오류: "볼트에 다른 마크다운 파일이 없습니다"
- 볼트에 최소 2개 이상의 마크다운 파일이 필요합니다 (현재 파일 제외)
- 다른 노트를 먼저 생성한 후 템플릿을 실행하세요

### 오류: "업로드된 파일이 없습니다"
- 모든 파일의 내용이 50자 미만이거나 비어있을 때 발생
- 더 많은 내용이 있는 노트를 생성하세요

### API 오류
- **401 Unauthorized**: API 키가 올바른지 확인하세요
- **429 Too Many Requests**: API 할당량을 확인하세요 (템플릿은 레이트 리밋 방지를 위해 자동으로 대기합니다)
- **네트워크 오류**: 인터넷 연결을 확인하세요

### 파일 업로드 실패
- 파일 내용이 너무 크면 업로드가 실패할 수 있습니다
- 처리할 파일 개수를 줄여보세요 (예: 30개 → 10개)

## 성능 및 제한사항

### 처리 시간
- 파일 10개: 약 10-15초
- 파일 20개: 약 20-30초
- 파일 30개: 약 30-45초

### API 할당량
- Gemini API의 무료 티어 할당량에 주의하세요
- 각 실행마다 여러 API 호출이 발생합니다:
  - Store 생성: 1회
  - 파일 업로드: N회 (파일 개수)
  - Store에 파일 추가: N회
  - generateContent: 1회
  - Store 삭제: 1회
  - 파일 삭제: N회

### 레이트 리밋 방지
템플릿은 다음과 같은 대기 시간을 포함합니다:
- 파일 업로드 후: 500ms
- Store에 파일 추가 후: 300ms
- 파일 삭제 후: 200ms

## Gemini API 참고 자료

- [Gemini API 문서](https://ai.google.dev/docs)
- [File Search API](https://ai.google.dev/api/files)
- [Gemini API 키 발급](https://makersuite.google.com/app/apikey)
- [Node.js SDK](https://www.npmjs.com/package/@google/genai)
- [Python SDK](https://pypi.org/project/google-genai/)

## 파일 구조

```
obsidiantemplate-gemini-file-researcher/
├── Template-08-Gemini-RAG.md       # Obsidian Templater 템플릿 (JavaScript)
├── file_search_manager.py          # Python 참고 클래스
├── README.md                        # 이 문서
└── examples/                        # 예제 파일들
    ├── Project-Overview.md
    ├── Technical-Architecture.md
    ├── Usage-Guide.md
    └── API-Reference.md
```

## 라이선스

MIT License

## 기여

이슈 및 Pull Request를 환영합니다!

## 변경 이력

### v2.0.0 (2025-11-18)
- Semantic Retrieval API에서 File Search API로 전환
- Multipart 파일 업로드 구현
- 자동 리소스 정리 기능 추가
- 처리 파일 개수 선택 기능 추가
- Python 참고 클래스 추가

### v1.0.0 (2025-11-18)
- 초기 릴리스 (Semantic Retrieval API 사용)
