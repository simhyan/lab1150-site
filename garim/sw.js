// 예전 웹 시험판의 서비스 워커를 스스로 지웁니다.
self.addEventListener('install', () => self.skipWaiting());
self.addEventListener('activate', e => e.waitUntil(self.registration.unregister()));
