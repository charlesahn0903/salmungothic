{{KOREAN}} {{FAMILY}} {{VERSION}}
{{LINE}}

한글과 라틴 문자가 자연스럽게 어울리는 둥근 고딕입니다.

[install] 폴더
[install]   static      굵기별 글꼴(TTF). 문서 작성 등 일반적인 용도에 적합합니다. 글꼴 이름은 {{KOREAN}}({{FAMILY}})입니다.
[install]   variable    가변 글꼴(TTF). 가변 글꼴을 지원하는 앱에 적합합니다. 글꼴 이름은 {{KOREAN}} VF({{VF}})입니다.
[install]   두 글꼴은 이름이 달라 함께 설치할 수 있습니다.
[otf] 내용
[otf]   굵기별 글꼴과 기울임꼴(OTF). 글꼴 이름은 {{KOREAN}}({{FAMILY}})입니다.
[otf]   TTF 글꼴과 이름이 같으므로 둘 중 하나만 설치하세요.
[web] 패키지
[web]   {{NPM}}            가변 글꼴(굵기, 옵티컬 사이즈)            font-family: "{{VF}}"
[web]   {{NPM}}-rond       가변 글꼴(굵기, 옵티컬 사이즈, 둥글기)    font-family: "{{VF}}"
[web]   {{NPM}}-static     굵기별 글꼴                               font-family: "{{FAMILY}}"
[web]   {{NPM}}-oblique    기울임꼴                                  font-family: "{{FAMILY}}", "{{VF}}"

[install otf] 설치
[install otf]   macOS      글꼴 파일을 모두 선택해 두 번 클릭한 뒤 서체 관리자에서 설치합니다.
[install otf]   Windows    글꼴 파일을 모두 선택해 마우스 오른쪽 버튼으로 클릭한 뒤 '설치'를 선택합니다.
[web] 사용
[web]   사용할 패키지의 폴더를 서버에 올리고 index.css를 불러옵니다.
[web]   가변 글꼴에 기울임꼴을 더할 때는 {{NPM}}-oblique의 variable.css를 불러옵니다.
[web]   자세한 방법은 각 폴더의 README.md에 있습니다.
[web] 
[web]   <link rel="stylesheet" href="/fonts/{{NPM}}/index.css">
[web]   body { font-family: "{{VF}}", system-ui, sans-serif; }

라이선스
{{TERMS}}

자세한 내용: {{URL}}


{{FAMILY}} {{VERSION}}
{{LINE}}

A rounded sans-serif in which Korean and Latin sit naturally together.

[install] Folders
[install]   static      One font per weight (TTF), for documents and general use. The font name is {{FAMILY}}.
[install]   variable    Variable font (TTF), for apps that support it. The font name is {{VF}}.
[install]   The two have different names, so you can install both.
[otf] Contents
[otf]   Static weights and obliques (OTF). The font name is {{FAMILY}}.
[otf]   The TTF fonts have the same name, so install only one of the two.
[web] Packages
[web]   {{NPM}}            Variable font (weight, optical size)               font-family: "{{VF}}"
[web]   {{NPM}}-rond       Variable font (weight, optical size, roundness)    font-family: "{{VF}}"
[web]   {{NPM}}-static     Static weights                                     font-family: "{{FAMILY}}"
[web]   {{NPM}}-oblique    Obliques                                           font-family: "{{FAMILY}}", "{{VF}}"

[install otf] Install
[install otf]   macOS      Select all font files, double-click them and install them in Font Book.
[install otf]   Windows    Select all font files, right-click them and choose Install.
[web] Usage
[web]   Upload the folder of the package you need to your server and load its index.css.
[web]   To add obliques to the variable font, load variable.css of {{NPM}}-oblique.
[web]   Each folder has a README.md with details.
[web] 
[web]   <link rel="stylesheet" href="/fonts/{{NPM}}/index.css">
[web]   body { font-family: "{{VF}}", system-ui, sans-serif; }

License
{{TERMS_EN}}

More information: {{URL}}
