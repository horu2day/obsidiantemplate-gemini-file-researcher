<%_*
// ========================================
// Gemini File Search API RAG Template
// Obsidian 볼트 내 파일들을 File Search로 활용하여 질문에 답변
// ========================================

// Gemini API 키 설정
const GEMINI_API_KEY = "AIzaSyAUyWPGBkl9fxpAh1O4uIGU87I2dpgSYOg";

// Gemini 모델 선택 (File Search 지원 모델)
const MODEL_NAME = await tp.system.suggester(
    ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.0-flash-exp"],
    ["gemini-1.5-flash", "gemini-1.5-pro", "gemini-2.0-flash-exp"],
    true,
    "사용할 Gemini 모델을 선택하세요.");

// 출력 옵션 선택
const user_output_option = await tp.system.suggester(
    ["① Callout", "② Markdown"],
    ["① Callout", "② Markdown"],
    true,
    "출력 옵션을 선택하세요.");

const USE_CALLOUT = user_output_option === "① Callout";

// 처리할 파일 개수 선택
const file_limit_option = await tp.system.suggester(
    ["최근 10개", "최근 20개", "최근 30개", "모든 파일"],
    [10, 20, 30, 9999],
    true,
    "처리할 파일 개수를 선택하세요.");

const FILE_LIMIT = file_limit_option;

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
function getVaultMarkdownFiles(limit = 30) {
    const files = app.vault.getMarkdownFiles();
    const currentFile = tp.config.target_file;

    // 현재 파일 제외하고 수정 시간 기준으로 정렬
    return files
        .filter(f => f.path !== currentFile.path)
        .sort((a, b) => b.stat.mtime - a.stat.mtime)
        .slice(0, limit);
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

// Base64 인코딩
function toBase64(str) {
    return btoa(unescape(encodeURIComponent(str)));
}

// ========================================
// Gemini File Search API 함수들
// ========================================

// File Search Store 생성
async function createFileSearchStore(displayName) {
    const url = `https://generativelanguage.googleapis.com/v1beta/fileSearchStores?key=${GEMINI_API_KEY}`;

    try {
        const response = await tp.obsidian.requestUrl({
            method: "POST",
            url: url,
            contentType: "application/json",
            body: JSON.stringify({
                displayName: displayName
            })
        });

        return response.json; // {name: "fileSearchStores/xxx", ...}
    } catch (error) {
        console.error('File Search Store 생성 오류:', error);
        throw error;
    }
}

// Gemini Files API로 파일 업로드
async function uploadFileToGemini(fileName, content, mimeType = "text/markdown") {
    const url = `https://generativelanguage.googleapis.com/upload/v1beta/files?key=${GEMINI_API_KEY}`;

    // 멀티파트 폼 데이터 구성
    const boundary = '----WebKitFormBoundary' + Math.random().toString(36).substring(2);
    const delimiter = `\r\n--${boundary}\r\n`;
    const closeDelimiter = `\r\n--${boundary}--`;

    // 메타데이터 파트
    const metadataPart = delimiter +
        'Content-Type: application/json; charset=UTF-8\r\n\r\n' +
        JSON.stringify({
            file: {
                displayName: fileName
            }
        });

    // 파일 데이터 파트
    const filePart = delimiter +
        `Content-Type: ${mimeType}\r\n\r\n` +
        content;

    const requestBody = metadataPart + filePart + closeDelimiter;

    try {
        const response = await tp.obsidian.requestUrl({
            method: "POST",
            url: url,
            headers: {
                'Content-Type': `multipart/related; boundary=${boundary}`,
                'X-Goog-Upload-Protocol': 'multipart'
            },
            body: requestBody
        });

        return response.json; // {file: {name: "files/xxx", ...}}
    } catch (error) {
        console.error(`파일 업로드 오류 (${fileName}):`, error);
        throw error;
    }
}

// File을 File Search Store에 추가
async function addFileToStore(storeName, fileName) {
    const url = `https://generativelanguage.googleapis.com/v1beta/${storeName}/files/${fileName}?key=${GEMINI_API_KEY}`;

    try {
        const response = await tp.obsidian.requestUrl({
            method: "POST",
            url: url,
            contentType: "application/json",
            body: JSON.stringify({})
        });

        return response.json;
    } catch (error) {
        console.error(`Store에 파일 추가 오류 (${fileName}):`, error);
        throw error;
    }
}

// File Search Store 삭제
async function deleteFileSearchStore(storeName) {
    const url = `https://generativelanguage.googleapis.com/v1beta/${storeName}?key=${GEMINI_API_KEY}&force=true`;

    try {
        await tp.obsidian.requestUrl({
            method: "DELETE",
            url: url
        });
    } catch (error) {
        console.error('File Search Store 삭제 오류:', error);
    }
}

// Gemini File을 삭제
async function deleteGeminiFile(fileName) {
    const url = `https://generativelanguage.googleapis.com/v1beta/${fileName}?key=${GEMINI_API_KEY}`;

    try {
        await tp.obsidian.requestUrl({
            method: "DELETE",
            url: url
        });
    } catch (error) {
        console.error(`파일 삭제 오류 (${fileName}):`, error);
    }
}

// ========================================
// File Search RAG 메인 함수
// ========================================

async function fileSearchRAG(files, question) {
    const storeName = `ObsidianVault_${Date.now()}`;
    let store = null;
    const uploadedFiles = [];

    try {
        // 1. File Search Store 생성
        console.log("File Search Store 생성 중...");
        store = await createFileSearchStore(storeName);
        console.log("Store 생성 완료:", store.name);

        // 2. 각 파일을 Gemini Files API로 업로드
        console.log(`${files.length}개 파일 업로드 중...`);
        for (const file of files) {
            const content = await readFileContent(file);
            if (content && content.trim()) {
                const cleanContent = removeFrontmatter(content);

                // 파일 내용이 너무 짧으면 스킵
                if (cleanContent.trim().length < 50) {
                    continue;
                }

                try {
                    // Gemini Files API로 업로드
                    const uploadResult = await uploadFileToGemini(
                        file.basename,
                        cleanContent,
                        "text/markdown"
                    );

                    if (uploadResult && uploadResult.file) {
                        uploadedFiles.push({
                            geminiFileName: uploadResult.file.name,
                            originalPath: file.path
                        });
                        console.log(`업로드 완료: ${file.basename} -> ${uploadResult.file.name}`);
                    }

                    // API 레이트 리밋 방지를 위한 대기
                    await new Promise(resolve => setTimeout(resolve, 500));
                } catch (error) {
                    console.error(`파일 업로드 실패 (${file.basename}):`, error);
                }
            }
        }

        console.log(`총 ${uploadedFiles.length}개 파일 업로드 완료`);

        if (uploadedFiles.length === 0) {
            throw new Error("업로드된 파일이 없습니다.");
        }

        // 3. 업로드된 파일들을 File Search Store에 추가
        console.log("File Search Store에 파일 추가 중...");
        for (const fileInfo of uploadedFiles) {
            try {
                await addFileToStore(store.name, fileInfo.geminiFileName);
                await new Promise(resolve => setTimeout(resolve, 300));
            } catch (error) {
                console.error(`Store에 파일 추가 실패 (${fileInfo.geminiFileName}):`, error);
            }
        }

        console.log("File Search Store 준비 완료");

        // 4. File Search를 사용하여 질문에 답변
        console.log("질문 처리 중...");
        const url = `https://generativelanguage.googleapis.com/v1beta/models/${MODEL_NAME}:generateContent?key=${GEMINI_API_KEY}`;

        const prompt = `당신은 Obsidian 볼트의 내용을 바탕으로 질문에 답변하는 AI 어시스턴트입니다.

업로드된 파일들의 내용을 검색하여 사용자의 질문에 답변하세요.
답변할 때는 어떤 파일에서 정보를 가져왔는지 출처를 명시해주세요.

질문: ${question}`;

        const response = await tp.obsidian.requestUrl({
            method: "POST",
            url: url,
            contentType: "application/json",
            body: JSON.stringify({
                contents: [{
                    parts: [{ text: prompt }]
                }],
                tools: [{
                    fileSearch: {
                        fileSearchStoreNames: [store.name]
                    }
                }],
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
        console.error('File Search RAG 오류:', error);
        throw error;
    } finally {
        // 5. 정리: Store 및 업로드된 파일 삭제
        console.log("정리 작업 시작...");

        if (store) {
            try {
                await deleteFileSearchStore(store.name);
                console.log("Store 삭제 완료");
            } catch (error) {
                console.error("Store 삭제 실패:", error);
            }
        }

        // 업로드된 파일들 삭제
        for (const fileInfo of uploadedFiles) {
            try {
                await deleteGeminiFile(fileInfo.geminiFileName);
                await new Promise(resolve => setTimeout(resolve, 200));
            } catch (error) {
                console.error(`파일 삭제 실패 (${fileInfo.geminiFileName}):`, error);
            }
        }

        console.log("정리 완료");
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
            const calloutContent = `> [!ai]- 🔍 ${MODEL_NAME} File Search 답변 (${timestamp})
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
            const markdownResponse = `\n----\n## 🔍 ${MODEL_NAME} File Search 답변\n\n**질문:** ${question}\n\n**답변 시각:** ${timestamp}\n\n${response}\n\n----\n`;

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
    // 볼트 내 마크다운 파일 가져오기
    console.log("볼트 파일 검색 중...");
    const vaultFiles = getVaultMarkdownFiles(FILE_LIMIT);

    if (vaultFiles.length === 0) {
        throw new Error("볼트에 다른 마크다운 파일이 없습니다.");
    }

    console.log(`${vaultFiles.length}개의 파일을 찾았습니다.`);

    // File Search RAG 실행
    console.log("File Search RAG 실행 중...");
    const response = await fileSearchRAG(vaultFiles, user_question);

    if (!response) {
        throw new Error('File Search RAG 실행 실패');
    }

    // 결과를 현재 파일에 추가
    await updateFileContent(file, user_question, response);

    console.log("✅ File Search 답변이 성공적으로 추가되었습니다.");

} catch (error) {
    console.error('❌ 메인 실행 중 오류 발생:', error);

    // 에러 메시지를 파일에 추가
    const errorMessage = `> [!error] File Search RAG 실행 오류\n> ${error.message}\n> \n> 자세한 내용은 개발자 콘솔을 확인하세요.\n\n`;
    const currentContent = await app.vault.read(file);
    await app.vault.modify(file, errorMessage + currentContent);
}
_%>
