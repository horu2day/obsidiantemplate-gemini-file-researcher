<%_*
// ========================================
// Gemini File Research RAG Template
// Obsidian 볼트 내 파일들을 RAG로 활용하여 질문에 답변
// ========================================

// Gemini API 키 설정
const GEMINI_API_KEY = "AIzaSyAUyWPGBkl9fxpAh1O4uIGU87I2dpgSYOg";

// Gemini 모델 선택
const MODEL_NAME = await tp.system.suggester(
    ["gemini-1.5-flash-latest", "gemini-1.5-pro-latest", "gemini-2.0-flash-exp"],
    ["gemini-1.5-flash-latest", "gemini-1.5-pro-latest", "gemini-2.0-flash-exp"],
    true,
    "사용할 Gemini 모델을 선택하세요.");

// 출력 옵션 선택
const user_output_option = await tp.system.suggester(
    ["① Callout", "② Markdown"],
    ["① Callout", "② Markdown"],
    true,
    "출력 옵션을 선택하세요.");

const USE_CALLOUT = user_output_option === "① Callout";

// RAG 모드 선택
const rag_mode = await tp.system.suggester(
    ["① Semantic Retrieval (고급 RAG)", "② Context Grounding (간단)"],
    ["semantic", "context"],
    true,
    "RAG 방식을 선택하세요.");

// 사용자 질문 입력
const user_question = await tp.system.prompt("질문을 입력하세요");

if (!user_question) {
    throw new Error("질문이 입력되지 않았습니다.");
}
_%>

<%_*
// ========================================
// 유틸리티 함수들
// ========================================

// 옵시디언 볼트 내 모든 마크다운 파일 가져오기
function getVaultMarkdownFiles() {
    const files = app.vault.getMarkdownFiles();
    // 현재 파일 제외
    const currentFile = tp.config.target_file;
    return files.filter(f => f.path !== currentFile.path);
}

// 파일 내용 읽기
async function readFileContent(file) {
    try {
        const content = await app.vault.read(file);
        return content;
    } catch (error) {
        console.error(`파일 읽기 오류 (${file.path}):`, error);
        return null;
    }
}

// Frontmatter 제거
function removeFrontmatter(content) {
    const match = content.match(/^---\n(.*?)\n---\n([\s\S]*)/s);
    if (!match) {
        return content;
    }
    return match[2];
}

// ========================================
// Semantic Retrieval API 함수들
// ========================================

// 코퍼스 생성
async function createCorpus(corpusName) {
    const url = `https://generativelanguage.googleapis.com/v1beta/corpora?key=${GEMINI_API_KEY}`;

    try {
        const response = await tp.obsidian.requestUrl({
            method: "POST",
            url: url,
            contentType: "application/json",
            body: JSON.stringify({
                displayName: corpusName
            })
        });

        return response.json.name; // corpus ID 반환
    } catch (error) {
        console.error('코퍼스 생성 오류:', error);
        throw error;
    }
}

// 문서 생성 및 청크 추가
async function createDocumentWithChunks(corpusName, documentName, chunks) {
    const url = `https://generativelanguage.googleapis.com/v1beta/${corpusName}/documents?key=${GEMINI_API_KEY}`;

    try {
        const chunkData = chunks.map(chunk => ({
            data: { stringValue: chunk.content },
            customMetadata: chunk.metadata || []
        }));

        const response = await tp.obsidian.requestUrl({
            method: "POST",
            url: url,
            contentType: "application/json",
            body: JSON.stringify({
                displayName: documentName,
                chunks: chunkData
            })
        });

        return response.json;
    } catch (error) {
        console.error(`문서 생성 오류 (${documentName}):`, error);
        throw error;
    }
}

// 코퍼스 쿼리 (Semantic Retrieval)
async function queryCorpus(corpusName, query, resultsCount = 5) {
    const url = `https://generativelanguage.googleapis.com/v1beta/${corpusName}:query?key=${GEMINI_API_KEY}`;

    try {
        const response = await tp.obsidian.requestUrl({
            method: "POST",
            url: url,
            contentType: "application/json",
            body: JSON.stringify({
                query: query,
                resultsCount: resultsCount
            })
        });

        return response.json.relevantChunks || [];
    } catch (error) {
        console.error('코퍼스 쿼리 오류:', error);
        throw error;
    }
}

// 코퍼스 삭제
async function deleteCorpus(corpusName) {
    const url = `https://generativelanguage.googleapis.com/v1beta/${corpusName}?key=${GEMINI_API_KEY}`;

    try {
        await tp.obsidian.requestUrl({
            method: "DELETE",
            url: url
        });
    } catch (error) {
        console.error('코퍼스 삭제 오류:', error);
    }
}

// ========================================
// Context Grounding 방식 (간단한 RAG)
// ========================================

async function contextGroundingRAG(files, question) {
    // 모든 파일 내용을 읽어서 컨텍스트로 구성
    let contextText = "다음은 Obsidian 볼트의 노트들입니다:\n\n";

    for (const file of files.slice(0, 20)) { // 최대 20개 파일로 제한
        const content = await readFileContent(file);
        if (content) {
            const cleanContent = removeFrontmatter(content);
            contextText += `\n## 📄 ${file.basename}\n파일 경로: ${file.path}\n\n${cleanContent}\n\n---\n`;
        }
    }

    // Gemini API 호출
    const url = `https://generativelanguage.googleapis.com/v1beta/models/${MODEL_NAME}:generateContent?key=${GEMINI_API_KEY}`;

    const prompt = `당신은 Obsidian 볼트의 내용을 바탕으로 질문에 답변하는 AI 어시스턴트입니다.

아래 제공된 노트들의 내용을 참고하여 사용자의 질문에 답변하세요.
답변할 때는 어떤 노트에서 정보를 가져왔는지 출처를 명시해주세요.

${contextText}

질문: ${question}

답변:`;

    try {
        const response = await tp.obsidian.requestUrl({
            method: "POST",
            url: url,
            contentType: "application/json",
            body: JSON.stringify({
                contents: [{ parts: [{ text: prompt }] }],
                generationConfig: {
                    temperature: 0.7,
                    topK: 40,
                    topP: 0.95,
                    maxOutputTokens: 2048,
                }
            })
        });

        return response.json.candidates[0].content.parts[0].text;
    } catch (error) {
        console.error('Context Grounding RAG 오류:', error);
        throw error;
    }
}

// ========================================
// Semantic Retrieval RAG (고급)
// ========================================

async function semanticRetrievalRAG(files, question) {
    const corpusName = `ObsidianVault_${Date.now()}`;
    let corpusId = null;

    try {
        // 1. 코퍼스 생성
        console.log("코퍼스 생성 중...");
        corpusId = await createCorpus(corpusName);
        console.log("코퍼스 생성 완료:", corpusId);

        // 2. 각 파일을 문서로 추가
        console.log(`${files.length}개 파일을 문서로 추가 중...`);
        for (const file of files.slice(0, 30)) { // 최대 30개 파일로 제한
            const content = await readFileContent(file);
            if (content && content.trim()) {
                const cleanContent = removeFrontmatter(content);

                // 파일을 청크로 분할 (간단한 방식: 단락별)
                const paragraphs = cleanContent.split(/\n\n+/).filter(p => p.trim().length > 50);

                const chunks = paragraphs.map((para, idx) => ({
                    content: para.trim(),
                    metadata: [
                        { key: "file_path", stringValue: file.path },
                        { key: "file_name", stringValue: file.basename },
                        { key: "chunk_index", numericValue: idx }
                    ]
                }));

                if (chunks.length > 0) {
                    await createDocumentWithChunks(corpusId, file.basename, chunks);
                }
            }
        }

        console.log("문서 추가 완료");

        // 3. 코퍼스 쿼리하여 관련 청크 가져오기
        console.log("관련 청크 검색 중...");
        const relevantChunks = await queryCorpus(corpusId, question, 10);

        if (!relevantChunks || relevantChunks.length === 0) {
            throw new Error("관련 정보를 찾을 수 없습니다.");
        }

        // 4. 검색된 청크로 컨텍스트 구성
        let contextText = "다음은 질문과 관련된 노트 내용입니다:\n\n";
        relevantChunks.forEach((chunk, idx) => {
            const metadata = chunk.chunk?.customMetadata || [];
            const fileName = metadata.find(m => m.key === "file_name")?.stringValue || "Unknown";
            const filePath = metadata.find(m => m.key === "file_path")?.stringValue || "";
            const content = chunk.chunk?.data?.stringValue || "";

            contextText += `\n### [${idx + 1}] ${fileName}\n`;
            contextText += `경로: ${filePath}\n`;
            contextText += `내용: ${content}\n`;
            contextText += `관련도: ${(chunk.chunkRelevanceScore || 0).toFixed(2)}\n\n`;
        });

        // 5. Gemini API로 최종 답변 생성
        const url = `https://generativelanguage.googleapis.com/v1beta/models/${MODEL_NAME}:generateContent?key=${GEMINI_API_KEY}`;

        const prompt = `당신은 Obsidian 볼트의 내용을 바탕으로 질문에 답변하는 AI 어시스턴트입니다.

아래는 시맨틱 검색을 통해 찾은 관련 노트 내용입니다:

${contextText}

이 정보를 바탕으로 다음 질문에 답변하세요. 답변 시 어떤 노트를 참고했는지 명시해주세요.

질문: ${question}

답변:`;

        const response = await tp.obsidian.requestUrl({
            method: "POST",
            url: url,
            contentType: "application/json",
            body: JSON.stringify({
                contents: [{ parts: [{ text: prompt }] }],
                generationConfig: {
                    temperature: 0.7,
                    topK: 40,
                    topP: 0.95,
                    maxOutputTokens: 2048,
                }
            })
        });

        return response.json.candidates[0].content.parts[0].text;

    } catch (error) {
        console.error('Semantic Retrieval RAG 오류:', error);
        throw error;
    } finally {
        // 6. 코퍼스 삭제 (정리)
        if (corpusId) {
            console.log("코퍼스 삭제 중...");
            await deleteCorpus(corpusId);
        }
    }
}

// ========================================
// 파일 업데이트 함수
// ========================================

// frontmatter와 내용을 분리하는 함수
function separateFrontmatterAndContent(content) {
    const match = content.match(/^---\n(.*?)\n---\n([\s\S]*)/s);
    if (!match) {
        return { frontmatter: '', content: content };
    }
    return {
        frontmatter: match[1],
        content: match[2]
    };
}

// 파일 내용을 업데이트하는 함수
async function updateFileContent(file, question, response) {
    try {
        const currentContent = await app.vault.read(file);
        const { frontmatter, content } = separateFrontmatterAndContent(currentContent);

        let newContent;
        if (USE_CALLOUT) {
            const timestamp = new Date().toLocaleString('ko-KR');
            const calloutContent = `> [!ai]- 🤖 ${MODEL_NAME} RAG 답변 (${timestamp})
> **질문:** ${question}
>
> **답변:**
${response.split('\n').map(line => `> ${line}`).join('\n')}

`;

            if (frontmatter) {
                newContent = `---\n${frontmatter}\n---\n\n${calloutContent}${content.trimStart()}`;
            } else {
                newContent = `${calloutContent}${content.trimStart()}`;
            }
        } else {
            const timestamp = new Date().toLocaleString('ko-KR');
            const markdownResponse = `\n----\n## 🤖 ${MODEL_NAME} RAG 답변\n\n**질문:** ${question}\n\n**답변 시각:** ${timestamp}\n\n${response}\n\n----\n`;

            if (frontmatter) {
                newContent = `---\n${frontmatter}\n---\n\n${markdownResponse}${content.trimStart()}`;
            } else {
                newContent = `${markdownResponse}${content.trimStart()}`;
            }
        }

        await app.vault.modify(file, newContent);
        return true;
    } catch (error) {
        console.error('파일 업데이트 중 오류 발생:', error);
        throw error;
    }
}

// ========================================
// 메인 실행 로직
// ========================================

const file = tp.config.target_file;

try {
    // 볼트 내 모든 마크다운 파일 가져오기
    console.log("볼트 파일 검색 중...");
    const vaultFiles = getVaultMarkdownFiles();

    if (vaultFiles.length === 0) {
        throw new Error("볼트에 다른 마크다운 파일이 없습니다.");
    }

    console.log(`${vaultFiles.length}개의 파일을 찾았습니다.`);

    let response;

    // 선택한 RAG 모드에 따라 실행
    if (rag_mode === "semantic") {
        console.log("Semantic Retrieval RAG 실행 중...");
        response = await semanticRetrievalRAG(vaultFiles, user_question);
    } else {
        console.log("Context Grounding RAG 실행 중...");
        response = await contextGroundingRAG(vaultFiles, user_question);
    }

    if (!response) {
        throw new Error('RAG 실행 실패');
    }

    // 결과를 현재 파일에 추가
    await updateFileContent(file, user_question, response);

    console.log("✅ RAG 답변이 성공적으로 추가되었습니다.");

} catch (error) {
    console.error('❌ 메인 실행 중 오류 발생:', error);

    // 에러 메시지를 파일에 추가
    const errorMessage = `> [!error] RAG 실행 오류\n> ${error.message}\n\n`;
    const currentContent = await app.vault.read(file);
    await app.vault.modify(file, errorMessage + currentContent);
}
_%>
