# 우리 청약 상황판

GitHub Pages로 올리는 암호 잠금 페이지 한 장이다. 공개 주소는 https://rudah96.github.io/cheongyak-board/ 이다.

`index.html` 내용은 [cheongyak-watch](https://github.com/rudah96/cheongyak-watch) 가 만들어 이 레포에 올린다. 공고 목록·판정·체크 데이터는 페이지 안에서 AES-GCM으로 잠겨 있고, 브라우저에서 전달받은 암호로만 풀린다. `https` 주소로 열어야 WebCrypto가 동작한다.

이 레포에서 `index.html` 을 직접 고치지 않는다. 다음 게시 때 덮인다. 화면·수집·암호화 로직은 `cheongyak-watch` 쪽에 있다.

## 이 레포에 있는 것

| 파일 | 역할 |
| --- | --- |
| `index.html` | 게시된 상황판. 자동 생성물 |
| `.nojekyll` | GitHub Pages가 Jekyll 처리를 건너뛰게 한다 |
| `tests/test_board.py` | 암호를 풀지 않고 게시 계약만 검사한다 |
| `.github/workflows/ci.yml` | 푸시·PR 때 위 테스트를 돌린다 |

GitHub Pages 배포는 저장소의 Pages 빌드가 담당한다. CI는 그 배포와 별도로, 생성된 페이지가 잠금 화면·암호문·필수 파일을 유지하는지 확인한다.

## 테스트

Node.js가 필요하다. 인라인 스크립트 문법 검사에 쓴다.

```bash
python3 -m unittest discover -s tests -v
```

테스트는 암호를 입력하거나 페이지를 열지 않는다. 평문 공고 데이터가 커밋되지 않았는지, `ENC` 필드가 있는지, 잠금 폼이 있는지만 본다.
