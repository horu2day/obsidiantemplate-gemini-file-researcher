"""
Gemini API의 File Search 기능을 쉽게 사용할 수 있도록 추상화한 클래스
Node.js 버전을 Python으로 변환
"""

import time
from typing import List, Dict, Optional, Union
from google import genai
from google.genai import types


class FileSearchManager:
    """
    Gemini File Search API를 관리하는 클래스
    """

    def __init__(self, api_key: str):
        """
        Args:
            api_key: Google Gemini API 키
        """
        if not api_key:
            raise ValueError('API 키가 필요합니다')

        self.client = genai.Client(api_key=api_key)

    def create_store(self, display_name: str) -> Dict:
        """
        새로운 File Search Store 생성

        Args:
            display_name: 스토어 이름

        Returns:
            생성된 스토어 정보
        """
        store = self.client.file_search_stores.create(
            config={'display_name': display_name}
        )
        return store

    def list_stores(self, page_size: int = 20) -> List[Dict]:
        """
        모든 File Search Store 목록 조회

        Args:
            page_size: 페이지당 항목 수 (기본값: 20)

        Returns:
            스토어 목록
        """
        stores = self.client.file_search_stores.list(
            config={'page_size': page_size}
        )
        store_list = []
        for store in stores:
            store_list.append(store)
        return store_list

    def delete_store(self, store_name: str, force: bool = True) -> None:
        """
        특정 스토어 삭제

        Args:
            store_name: 삭제할 스토어 이름 (예: 'fileSearchStores/xxx')
            force: 비어있지 않은 스토어도 강제 삭제 (기본값: True)
        """
        self.client.file_search_stores.delete(
            name=store_name,
            config={'force': force}
        )

    def upload_file(
        self,
        file_path: str,
        store_name: str,
        mime_type: Optional[str] = None,
        poll_interval: int = 5000
    ) -> Dict:
        """
        스토어에 파일 업로드

        Args:
            file_path: 업로드할 파일 경로
            store_name: 스토어 이름 (예: 'fileSearchStores/xxx')
            mime_type: 파일의 MIME 타입 (예: 'application/x-hwp')
            poll_interval: 업로드 완료 체크 간격 (밀리초, 기본값: 5000)

        Returns:
            완료된 작업 정보
        """
        upload_params = {
            'file': file_path,
            'file_search_store_name': store_name,
        }

        # MIME 타입이 지정된 경우 config에 추가
        if mime_type:
            upload_params['config'] = {'mime_type': mime_type}

        operation = self.client.file_search_stores.upload_to_file_search_store(
            **upload_params
        )

        # 업로드 완료까지 대기
        while not operation.done:
            time.sleep(poll_interval / 1000)  # 밀리초를 초로 변환
            operation = self.client.operations.get(operation=operation)

        return operation

    def list_documents(self, store_name: str) -> List[Dict]:
        """
        스토어 내 문서 목록 조회

        Args:
            store_name: 스토어 이름 (예: 'fileSearchStores/xxx')

        Returns:
            문서 목록
        """
        documents = self.client.file_search_stores.documents.list(
            parent=store_name
        )
        doc_list = []
        for doc in documents:
            doc_list.append(doc)
        return doc_list

    def delete_document(self, document_name: str, force: bool = True) -> None:
        """
        스토어에서 문서 삭제

        Args:
            document_name: 삭제할 문서 이름 (예: 'fileSearchStores/xxx/documents/yyy')
            force: 강제 삭제 여부 (기본값: True)
        """
        self.client.file_search_stores.documents.delete(
            name=document_name,
            config={'force': force}
        )

    def search(
        self,
        query: str,
        store_names: Union[str, List[str]],
        model: str = 'gemini-2.5-flash'
    ) -> str:
        """
        File Search를 사용하여 질문에 답변

        Args:
            query: 질문 내용
            store_names: 검색할 스토어 이름(들)
            model: 사용할 모델 (기본값: 'gemini-2.5-flash')

        Returns:
            답변 텍스트
        """
        # store_names를 리스트로 정규화
        store_name_list = store_names if isinstance(store_names, list) else [store_names]

        response = self.client.models.generate_content(
            model=model,
            contents=query,
            config=types.GenerateContentConfig(
                tools=[types.Tool(
                    file_search=types.FileSearchTool(
                        file_search_store_names=store_name_list
                    )
                )]
            )
        )

        return response.text

    def get_store_info(self, store_name: str) -> Dict:
        """
        스토어 정보 조회 (디버깅용)

        Args:
            store_name: 스토어 이름

        Returns:
            스토어 정보 (documentCount, documents)
        """
        docs = self.list_documents(store_name)
        return {
            'store_name': store_name,
            'document_count': len(docs),
            'documents': docs
        }


# 사용 예제
if __name__ == '__main__':
    # API 키 설정
    API_KEY = 'YOUR_API_KEY_HERE'

    # FileSearchManager 인스턴스 생성
    manager = FileSearchManager(API_KEY)

    # 1. 스토어 생성
    print("스토어 생성 중...")
    store = manager.create_store('MyObsidianVault')
    store_name = store['name']
    print(f"스토어 생성 완료: {store_name}")

    # 2. 파일 업로드
    print("파일 업로드 중...")
    operation = manager.upload_file(
        file_path='./example.md',
        store_name=store_name,
        mime_type='text/markdown'
    )
    print("파일 업로드 완료")

    # 3. 문서 목록 조회
    print("문서 목록 조회 중...")
    docs = manager.list_documents(store_name)
    print(f"문서 수: {len(docs)}")

    # 4. 검색
    print("검색 중...")
    answer = manager.search(
        query="이 문서의 주요 내용은 무엇인가요?",
        store_names=store_name
    )
    print(f"답변: {answer}")

    # 5. 스토어 삭제
    print("스토어 삭제 중...")
    manager.delete_store(store_name, force=True)
    print("완료")
