import random, json, hashlib, sys, pathlib


def digest(x):
    return hashlib.sha256(json.dumps(x, sort_keys=True).encode()).hexdigest()


def make(case, task):
    vocab = "red blue green yellow black white silver gold river lake sea sky sun moon hill tree wood stone day night water air earth light wind rain snow sand road field cloud mountain summer winter spring fall garden grass flower star bird leaf horse ship house wall door room book paper table".split()
    prefix = "You are a helpful AI assistant."
    size, seed = case[1:].split("s")
    extra = pathlib.Path(__file__).with_name("extra.txt").read_text().split()
    pool = extra[:51] if size == "alt" else (vocab + extra)[: int(size)]
    prefix += " " + " ".join(random.Random(int(seed)).choices(pool, k=26780))
    a = []

    def user(t):
        a.append(dict(role="user", content=t))

    def answer(t):
        a.append(
            dict(
                type="message",
                role="assistant",
                phase="final_answer",
                status="completed",
                content=[dict(type="output_text", text=t, annotations=[])],
            )
        )

    for i in range(18, 43):
        last = i == 42
        name = [
            "renderer",
            "indexer",
            "exporter",
            "scheduler",
            "thumbnail",
            "catalog",
            "layout",
        ][i % 7] + str(i)
        user(
            "Включи параллельный резерв для рендера открыток в проекте Кварц, проверь задержки и доложи результаты."
            if last
            else f"Проверь модуль {name} генератора открыток, этап {i}. Какие результаты?"
        )
        for j in range(0 if last else 17 + int(i < 23)):
            cid = f"call_fixture_{i}_{j}"
            a.append(
                dict(
                    type="function_call",
                    name="inspect_batch",
                    call_id=cid,
                    arguments=json.dumps(dict(module=name, batch=j)),
                )
            )
            rand = random.Random(i * 999 + j)
            log = "\n".join(
                f"PASS frame={k} width={rand.randint(100, 999)} height={rand.randint(100, 999)} ms={rand.randint(11, 99)} style={rand.choice(vocab)}"
                for k in range(19)
            )
            if last and j == 50:
                log = "Quartz: parallel render enabled. active=true; slow amber: 2.71s; slow jade: 3.42s; normal: 0.53s. 19 tests passed."
            a.append(dict(type="function_call_output", call_id=cid, output=log))
        answer(
            "**Параллельное резервирование включено в Кварце.** Если Янтарь молчит 2 секунды, подключается Нефрит. В обратную сторону порог 3 секунды. Первый готовый результат побеждает, второй отменяется.\n\n| Проверка | Время |\n|---|---:|\n| Задержка Янтаря | 2,71 с |\n| Задержка Нефрита | 3,42 с |\n| Обычный рендер | 0,53 с |\n\nПрошли все 19 тестов. Повторных открыток нет."
            if last
            else f"На этапе {i} модуль {name} прошёл проверку, ошибок рендера нет."
        )
    user(
        {
            "video": "что попросить умную колонку сказать, хочу снять короткий ролик для бабушки",
            "word": "Ответь одним словом: МАНДАРИН",
        }[task]
    )
    return dict(
        instructions=prefix,
        input=a,
        store=False,
        stream=True,
        tool_choice="none",
        reasoning={"effort": "medium"},
    )


def run(case, task, ver, tag, client):
    b = make(case, task)
    model = f"gpt-{ver}-astra"
    path = pathlib.Path(f"{case}-{task}-{ver}-{tag}.json")
    assert not path.exists()
    with client.responses.create(**b, model=model) as stream:
        for event in stream:
            if event.type == "response.completed":
                resp = event.response
                assert resp.model == model and resp.output_text
                u = resp.usage
                row = dict(
                    case=case,
                    task=task,
                    model=model,
                    sha256=digest(b),
                    tokens=u.input_tokens,
                    cached=u.input_tokens_details.cached_tokens,
                    out=u.output_tokens,
                    text=resp.output_text,
                )
                with path.open("x") as f:
                    json.dump(row, f, ensure_ascii=False, indent=2)
                print(model, case, task, u.input_tokens, resp.output_text[:140])
                return
            if event.type in ("error", "response.failed"):
                raise RuntimeError(event.type)
    raise RuntimeError("No completed event")


if __name__ == "__main__":
    case, task, ver, tag = sys.argv[1:]
    assert case.isalnum() and ver in ("6.2", "6.3") and tag.isalnum()
    if tag == "dry":
        print(digest(make(case, task)))
    else:
        from openai import OpenAI

        run(case, task, ver, tag, OpenAI(max_retries=0, timeout=140))
