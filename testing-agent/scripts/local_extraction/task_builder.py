"""Build deterministic local-LLM extraction tasks from frozen scenarios."""

PLATFORMS = ("DeepSeek", "Llama")


def make_tasks(scenarios):
    return [
        dict(
            task_id=f'{scenario["task_id"]}-{("DS" if platform == PLATFORMS[0] else "LL")}-R1',
            platform=platform,
            **{key: value for key, value in scenario.items() if key != "task_id"},
            scenario_task_id=scenario["task_id"],
        )
        for scenario in scenarios
        for platform in PLATFORMS
    ]
