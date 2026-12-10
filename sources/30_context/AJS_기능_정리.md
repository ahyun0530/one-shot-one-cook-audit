# AJS 기능 정리

[ajs 요구사항 명세서](ajs%20%EC%9A%94%EA%B5%AC%EC%82%AC%ED%95%AD%20%EB%AA%85%EC%84%B8%EC%84%9C%2042919a85a51f80348365f9f261765264.md)

[LangGraph](LangGraph%2042719a85a51f8081891fff5be39d55e3.md)

[레시피 데이터](%EB%A0%88%EC%8B%9C%ED%94%BC%20%EB%8D%B0%EC%9D%B4%ED%84%B0%2042719a85a51f805fa066f1834f99365f.md)

[영상 생성](%EC%98%81%EC%83%81%20%EC%83%9D%EC%84%B1%2042619a85a51f80b798d0ee7a11ebf67d.md)

[OCR](OCR%2041e19a85a51f80479804cd2ad5ad6322.md)

---

### 기능 조사 및 범위

**A. LG 가전 연동**

- ThinQ API
- 광파오븐·전자레인지·인덕션 연동
- 가전 설정, 상태 조회, 완료 알림 가능 범위

**B. 외부 콘텐츠 및 공유 기능**

- 유튜브·인스타그램 API
- 영상·자막·레시피 활용 및 저작권
- Flutter 앱 공유 데이터 수신 기능

**C. 사용자 상호작용**

- STT·TTS
- 음성 상시 대기 및 실시간 상호작용
- 카메라 자동 캡처
- 손 및 조리 동작 인식

**D. Vision AI 및 콘텐츠 생성**

- OCR
- Vision LLM
- 조리 중 재료 및 음식 상태 인식
- 이미지 품질 판단
- 영상 생성 AI

**E. 핵심 Agent 및 데이터 설계**

- LangGraph
- 레시피 데이터 및 DB
- 타임라인 생성·재계산
- 개인화 및 조리 이력
- 백엔드 아키텍처

### STT, TTS

- [speech_to_text 공식 패키지](https://pub.dev/packages/speech_to_text?utm_source=chatgpt.com)
- [Android SpeechRecognizer 공식 문서](https://developer.android.com/reference/android/speech/SpeechRecognizer?utm_source=chatgpt.com)

| 구분 | 사용 기술 | 종류 | 역할 |
| --- | --- | --- | --- |
| 마이크 입력 | `record` | Flutter 라이브러리 | 실시간 음성 데이터 수집 |
| 음성 감지 | `vad` | Flutter 라이브러리 | 사람의 발화 시작·종료 감지 |
| 감지 모델 | Silero VAD | 경량 AI 모델 | 스마트폰에서 음성 감지 |
| STT | `gpt-4o-mini-transcribe` | OpenAI API | 음성을 텍스트로 변환 |
| 명령 판단 | 규칙 기반 + LLM | 자체 로직 + API | 명령과 일반 질문 분류 |
| 에이전트 | LangGraph | 프레임워크 | 조리 단계 판단 및 실행 |
| TTS | `flutter_tts` | Flutter 라이브러리 | 음성 안내 |
| 통신 | WebSocket / HTTP | 통신 방식 | 앱과 서버 간 데이터 전달 |

![image.png](image%2010.png)

---

![image.png](image%2011.png)