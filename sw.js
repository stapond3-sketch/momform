/* 맘폼 — PWA 설치 지원용 최소 서비스워커 (캐시 없음 · 항상 네트워크)
   2026-12-21: beforeinstallprompt 설치 조건 충족을 위해 등록. 콘텐츠는 캐시하지 않아 항상 최신 페이지가 보입니다. */
self.addEventListener('install', function () { self.skipWaiting(); });
self.addEventListener('activate', function (event) { event.waitUntil(self.clients.claim()); });
self.addEventListener('fetch', function (event) { /* 기본 네트워크 요청 그대로 처리 */ });
