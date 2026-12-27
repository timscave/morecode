"""From a thumb down in production to a new test question: log it, read it, write it down with its
right answer, check it, add it. The questions prompts are tuned on go from 120 to 121; the part kept aside is not touched."""

from visuals import at, go, scene, step

s = scene(wide=(340, 390))
s.part("answer", "phone", at(80, 60), name="An answer", note="thumb down")
s.part("log", "database", at(250, 60), name="Log", note="question, chunks, prompt")
s.part("read", "person", at(250, 190), name="A person reads it")
s.part("set", "table", at(80, 190, value=(-52, 0)), name="Questions", note="prompts are tuned on")
s.part("run", "server", at(80, 320), name="Next run", note="every new prompt")
s.wire("keep", "answer", "log")
s.wire("open", "log", "read")
s.wire("write", "read", "set")
s.wire("score", "set", "run")

step("An engineer gives an answer a thumb down. It is logged with the question, the 5 chunks and the prompt version.", s.draw(now="keep", moves=[go("keep", tag="log")], values={"set": "120"}))
step("A person reads it. Was the answer wrong? If so, where: not there, not found or not used?", s.draw(now="open", moves=[go("open", tag="read")], values={"set": "120"}))
step("The question is cleaned of names and addresses, and written with its right answer and the chunks that hold it.", s.draw(now="write", moves=[go("write", tag="new")], values={"set": "120"}))
step("A second person checks it. It joins the questions prompts are tuned on, not the ones kept aside: 121.", s.draw(now="set", values={"set": ("121", "done")}))
step("New prompts now run on the 121; the part kept aside is not touched.", s.draw(now="score", moves=[go("score", tag="121")], values={"set": "121"}))
