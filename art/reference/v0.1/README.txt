MOCHI RONG 픽셀 스프라이트 v0.1

[Unity 임포트 설정] (모든 PNG 공통)
- Texture Type: Sprite (2D and UI)
- Pixels Per Unit: 32 (fx는 16x16이지만 같은 32로 두면 크기 비율이 맞음)
- Filter Mode: Point (no filter)   <- 안 하면 흐릿해짐
- Compression: None
- Generate Mip Maps: OFF   <- 켜면 축소 시 픽셀이 뭉개짐
- sheet_*.png 쓸 때는 Sprite Mode: Multiple -> Sprite Editor -> Slice -> Grid By Cell Size (32x32 / fx는 16x16)
- 카메라: Pixel Perfect Camera 컴포넌트 추가 (Assets PPU 32)

[sheet_mochirong_32 순서]
0 idle_0  1 idle_1  2 blink  3 squash  4 stretch  5 recover  6 happy
- 숨쉬기: idle_0 <-> idle_1 (각 0.3초), 가끔 blink
- 터치(쫀득): squash(누르는 동안 유지) -> 손 떼면 stretch(0.09초) -> recover(0.11초) -> happy
  돌아올 때를 느리게, 튕길 때를 빠르게 해야 젤리가 아니라 '모찌' 느낌이 남
  (위 시간은 32px 프레임 전환용 수치다. 큰 모찌의 스프링 복귀는 0.4~0.7초 — GDD 2.6.1)

[sheet_flavors_32 순서]
0 plain  1 strawberry  2 mugwort(쑥)  3 choco  4 mango  5 cut_section(자른 단면)

[sheet_fx_16 순서]
0~2 puff(밀가루 퐁)  3~4 sparkle(반짝)

[생성 스크립트]
- 이 폴더의 PNG를 만든 스크립트는 tools/art/make_sprites.py 로 옮겼다 (예전 위치: art/reference/make_sprites.py).
- 다시 돌리면 결과는 tools/art/out/v0.1/ 에 생긴다. 이 폴더(레퍼런스)는 덮어쓰지 않는다.
- 색은 tools/art/palette.json, 검수는 tools/art/validate.py (GDD 2.9).
- 이 폴더의 파일 이름은 생성 규칙(<분류>_<이름>_<상태>_<프레임>.png)보다 먼저 만들어져 이름 검사만 통과하지 못한다. 레퍼런스라 이름을 바꾸지 않는다.
