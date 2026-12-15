#!/bin/sh
# Runs every walk against build/aic-dc-licence-manager.html. Each prints what it saw; a walk fails when it stops with an error or prints a failure.
cd "$(dirname "$0")"; mkdir -p shots; fail=0
for t in walk c17a marks c3 c7 d232 once panel gates2 open1 ord r95 r41 r98 r99 r100 r101 r102 r103 r104 r105 r106 r107 r108 r109 r109b r110 r111 r113 r114 r115 r116 r117 c2b hist life r121 r160 r163 r164 r166 r167 r168 r170 r171 r173 r146 r147 r148 r149 r150 r153 r159 r161 url r165 fold enter start credit r198 r200 r201 r203 r204 r205 r206 r207 r209 r210 r211 r215 r218 r221 r223 r224 r226 r229 r230 r232 r235 r250 r253 r256 r257 r258 r259 r264 r267 r274 r284 r285 r299 r304 r306 r308 r309 r311 r316 r317 r318 r320 r310 r326 r329 r324 r331 r330 r333 r334 r335 r336 r337 r338 r339 r341 r342 r343 r344 r345 r346 r347 r348 r349 r352 r354 r356 r350 r357 r357s r367 r358 r359 r360 r361 r362 r363 r364 r365 r366 r368 r369 r370 r371 r372 r373 r374 r379 r380 r381 r382 r384 r385 r386 r387 r388 r389 r390 r392 r375 r376 r377 r378 r393 r394 r395 r396 r397 r398 r399 r400 r401 r402 r403 r404 r405 r406 r407 r408 r409 r410 r411 r412 r413 r415 r416 r417 r418 r419 r420 r421 r422 r423 r424 r425 r426 r427 r428 r429 r430 r431 r432 r433 r434 r435 r436 r437 r438 r439 comet rightangles curfill r441 r442 r443 r444 r445 r446 r447 r448 r449 r452 r327 private_words; do
  if python3 $t.py > shots/$t.txt 2>&1 && ! grep -qE '(^|[^A-Za-z])FAIL([^A-Za-z]|$)|^MISSING |PAGEERROR|Traceback' shots/$t.txt; then echo "pass $t"; else echo "FAIL $t (see tests/shots/$t.txt)"; fail=1; fi
done
python3 lines_catalogue.py
if python3 bar_foot.py > shots/bar_foot.txt 2>&1; then echo "pass bar_foot"; else echo "FAIL bar_foot (see tests/shots/bar_foot.txt)"; grep MISMATCH shots/bar_foot.txt; fail=1; fi
exit $fail
