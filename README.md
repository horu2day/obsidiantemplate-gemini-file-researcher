# Obsidian Templater - Gemini File Research RAG

Obsidian 볼트 내 파일들을 RAG(Retrieval-Augmented Generation)로 활용하여 질문에 답변하는 Templater 템플릿입니다.

## 주요 기능

- **Gemini File Research API 사용**: Google Gemini의 Semantic Retrieval API를 활용한 고급 RAG
- **두 가지 RAG 모드**:
  - **Semantic Retrieval (고급)**: Gemini Semantic Retrieval API를 사용하여 관련 문서 청크를 지능적으로 검색
  - **Context Grounding (간단)**: 볼트 파일들을 컨텍스트로 직접 제공하는 간단한 방식
- **자동 파일 수집**: 옵시디언 볼트 내 모든 마크다운 파일 자동 검색
- **출처 명시**: 답변에 참고한 노트 정보 포함
- **다양한 출력 형식**: Callout 또는 Markdown 형식 선택 가능

## 설치 방법

1. Obsidian에 [Templater](https://github.com/SilentVoid13/Templater) 플러그인 설치
2. `Template-08-Gemini-RAG.md` 파일을 Templater 템플릿 폴더에 복사
3. Templater 설정에서 템플릿 폴더 경로 지정

## 사용 방법

1. 옵시디언에서 새 노트를 생성하거나 기존 노트를 엽니다
2. Templater 명령 팔레트를 열고 (Ctrl/Cmd + P) "Template-08-Gemini-RAG" 템플릿을 선택
3. 다음 옵션들을 선택합니다:
   - **Gemini 모델**: `gemini-1.5-flash-latest`, `gemini-1.5-pro-latest`, `gemini-2.0-flash-exp` 중 선택
   - **출력 형식**: Callout 또는 Markdown
   - **RAG 모드**: Semantic Retrieval (고급) 또는 Context Grounding (간단)
4. 질문을 입력합니다
5. 템플릿이 볼트 내 파일들을 분석하여 답변을 생성하고 현재 노트에 추가합니다

## RAG 모드 설명

### 1. Semantic Retrieval (고급 RAG)

Google Gemini의 Semantic Retrieval API를 사용하여 실제 RAG 시스템을 구축합니다.

**작동 방식:**
1. 임시 코퍼스(Corpus) 생성
2. 볼트 내 파일들을 문서로 변환하여 코퍼스에 추가
3. 각 문서를 의미있는 청크(Chunk)로 분할
4. 사용자 질문과 가장 관련성 높은 청크를 시맨틱 검색으로 찾기
5. 검색된 청크를 컨텍스트로 사용하여 Gemini API로 답변 생성
6. 사용 후 코퍼스 자동 삭제

**장점:**
- 정확한 시맨틱 검색
- 관련성 점수 제공
- 대량의 문서에서도 효율적

**제한사항:**
- 최대 30개 파일까지 처리
- API 호출 시간이 다소 소요됨

### 2. Context Grounding (간단한 RAG)

볼트 파일들의 내용을 직접 컨텍스트로 제공하는 간단한 방식입니다.

**작동 방식:**
1. 볼트 내 파일들의 내용을 읽기
2. 모든 파일 내용을 하나의 컨텍스트로 결합
3. 질문과 함께 Gemini API에 전달
4. 답변 생성

**장점:**
- 구현이 간단하고 빠름
- 추가 API 호출 불필요

**제한사항:**
- 최대 20개 파일까지 처리
- 토큰 제한에 주의 필요

## 출력 예시

### Callout 형식
```markdown
> [!ai]- 🤖 gemini-1.5-flash-latest RAG 답변 (2025-11-18 14:30:00)
> **질문:** 프로젝트의 주요 아키텍처는 무엇인가요?
>
> **답변:**
> 프로젝트는 마이크로서비스 아키텍처를 사용합니다.
> (참고: Architecture.md, System-Design.md)
```

### Markdown 형식
```markdown
----
## 🤖 gemini-1.5-flash-latest RAG 답변

**질문:** 프로젝트의 주요 아키텍처는 무엇인가요?

**답변 시각:** 2025-11-18 14:30:00

프로젝트는 마이크로서비스 아키텍처를 사용합니다.
(참고: Architecture.md, System-Design.md)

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

### 함수 목록

- `getVaultMarkdownFiles()`: 볼트 내 마크다운 파일 가져오기
- `readFileContent(file)`: 파일 내용 읽기
- `removeFrontmatter(content)`: Frontmatter 제거
- `createCorpus(corpusName)`: Gemini 코퍼스 생성
- `createDocumentWithChunks(corpusName, documentName, chunks)`: 문서 및 청크 추가
- `queryCorpus(corpusName, query, resultsCount)`: 코퍼스 쿼리
- `deleteCorpus(corpusName)`: 코퍼스 삭제
- `contextGroundingRAG(files, question)`: Context Grounding 방식 RAG
- `semanticRetrievalRAG(files, question)`: Semantic Retrieval 방식 RAG
- `updateFileContent(file, question, response)`: 답변을 파일에 추가

## 문제 해결

### 오류: "볼트에 다른 마크다운 파일이 없습니다"
- 볼트에 최소 2개 이상의 마크다운 파일이 필요합니다 (현재 파일 제외)
- 다른 노트를 먼저 생성한 후 템플릿을 실행하세요

### 오류: "관련 정보를 찾을 수 없습니다"
- Semantic Retrieval 모드에서 질문과 관련된 내용이 없을 때 발생
- Context Grounding 모드를 시도하거나 질문을 더 구체적으로 수정하세요

### API 오류
- API 키가 올바른지 확인하세요
- Gemini API 할당량을 확인하세요
- 네트워크 연결을 확인하세요

## Gemini API 참고 자료

- [Gemini API 문서](https://ai.google.dev/docs)
- [Semantic Retrieval API](https://ai.google.dev/api/semantic-retrieval)
- [Gemini API 키 발급](https://makersuite.google.com/app/apikey)

## 라이선스

MIT License

## 기여

이슈 및 Pull Request를 환영합니다!
