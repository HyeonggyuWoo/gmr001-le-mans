# Streamlit Community Cloud 배포

## 1. GitHub 저장소 준비

GitHub 계정으로 로그인하고 새 저장소를 만드세요. 공개 범위는 원하는 대로 선택할 수 있습니다. 이 프로젝트의 공개 배포본에는 직접 만든 차량 도식이 들어 있습니다. Genesis 사진은 공식 미디어룸 링크로 안내합니다.

GitHub 웹사이트에서 업로드하려면 저장소의 Add file → Upload files를 선택하고 이 폴더 **안의 파일과 폴더**를 올린 뒤 Commit changes를 누르세요. app.py와 requirements.txt가 저장소 첫 화면에 보여야 합니다. 숨김 폴더 .streamlit도 포함하세요.

Mac 터미널과 GitHub CLI를 쓰려면 압축을 푼 폴더에서 다음을 실행할 수도 있습니다.

```bash
gh auth login
git init -b main
git add .
git commit -m "Add Le Mans 19 dashboard"
gh repo create gmr001-le-mans --private --source . --remote origin --push
```

이미 저장소가 있거나 같은 이름을 사용 중이라면 새 저장소 이름을 선택하세요. Git 작성자 설정 오류가 나오면 GitHub 안내에 따라 본인 이름과 이메일을 설정하세요.

## 2. Streamlit 배포

1. https://share.streamlit.io 에 접속해 GitHub로 로그인하고 저장소 접근을 연결합니다.
2. Create app → 기존 GitHub 저장소 사용을 선택합니다.
3. Repository는 방금 만든 저장소, Branch는 main, Main file path는 app.py로 지정합니다.
4. Advanced settings에서 Python 3.11을 선택합니다.
5. App URL에 원하는 이름을 입력합니다. 예시는 gmr001-le-mans-19입니다. 이름 사용 가능 여부는 배포 화면에서 확인됩니다.
6. Deploy를 누릅니다.
7. 공유하려면 앱의 Share 또는 설정 → Sharing에서 공개 범위를 확인하세요. 공개 앱은 링크를 받은 사람이 로그인 없이 볼 수 있습니다. 비공개 앱은 초대한 사용자가 로그인해야 합니다.

## 참고

- https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy
- https://docs.streamlit.io/deploy/streamlit-community-cloud/share-your-app
- https://newsroom.genesis.com/terms-of-use/
- 공유 URL은 배포 후 확정됩니다.
