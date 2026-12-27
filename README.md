# teamentry.github.io

TeamEntry 앱 소개, 지원, 개인정보 처리방침 사이트입니다. https://teamentry.github.io

## 폴더

| 폴더 | 내용 |
| --- | --- |
| `content/site/<언어>.json` | 메뉴, 홈, 푸터 같은 공통 문구 |
| `content/apps/<앱>/app.json` | 순서, App Store와 Google Play 주소, 출시 전 여부 |
| `content/apps/<앱>/<언어>.json` | 앱 이름, 소개, 기능, 지원(`support`), 개인정보 처리방침(`privacy`) |
| `assets/site.css` | 스타일 |
| `assets/apps/<앱>/` | `icon.png`, `screens/<언어>/*.jpg`, 넓은 그림 `wide.jpg` 또는 `wide/<언어>.jpg` |
| `build/build.py` | 위 파일로 `_site/`에 페이지를 만듭니다 |
| `build/redirects.json` | 예전 주소와 새 주소 |
| `build/apple-app-site-association` | 유니버설 링크·앱 클립 연결 파일. `_site/.well-known/`에 확장자 없이 복사합니다(키꾸 `/kiku/t/<테마 ID>` 공유 링크) |

언어는 `en`, `ko`, `ja`, `zh-Hans`, `fr`입니다. 중국어 간체 페이지 주소는 `/zh/`입니다.
스크린샷이 없는 언어는 영어 스크린샷을 씁니다.

## 고치기

- 글은 `content/`, 그림은 `assets/`만 고칩니다. `_site/`는 커밋하지 않습니다.
- 앱을 추가하려면 `content/apps/<앱>/`에 `app.json`과 다섯 언어 파일을, `assets/apps/<앱>/`에 아이콘과 스크린샷을 넣습니다.
- 앱 주소를 바꾸면 예전 주소를 `build/redirects.json`에 남깁니다. App Store Connect에 적힌 지원, 개인정보 주소가 계속 열려야 합니다.
- 공식 사이트이므로 초안 표시나 임시 문구를 올리지 않습니다.
- `404.html`은 `build.py`의 `not_found()`가 만듭니다. `/kiku/t/`로 시작하는 주소(키꾸 테마 공유 링크)는 iPhone 밖에서 열었을 때 보일 키꾸 안내로, 그 밖에는 페이지 없음 안내로 보입니다. iPhone에서는 키꾸 앱이나 앱 클립이 링크를 받습니다.

## 미리보기

```bash
python3 build/build.py && python3 -m http.server -d _site 8000
```

## 배포

main에 머지하면 GitHub Actions가 빌드해서 GitHub Pages에 올립니다. PR에서는 빌드만 확인합니다.
