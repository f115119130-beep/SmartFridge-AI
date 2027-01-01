def declaration(name, desc, props, required):
    return dict(
        name=name,
        description=desc,
        parameters=dict(type="OBJECT", properties=props, required=required),
    )


FUNCTIONS = [
    dict(
        name="get_inventory",
        description="查詢完整即時庫存。任何庫存問題都要先呼叫，依結果篩選食材。",
    ),
    declaration(
        "propose_inventory",
        "明確新增、扣除或修改食材時傳入完整中文指令，例如「新增3顆雞蛋、2瓶牛奶」、「用掉2顆雞蛋」、「雞蛋改成5顆」。一次傳全部。只建立待確認提案。",
        {"request": {"type": "STRING"}},
        ["request"],
    ),
    declaration(
        "fridge",
        "只用於食譜推薦、料理或圖片問題。",
        {"request": {"type": "STRING"}},
        ["request"],
    ),
]
TOOLS = [
    dict(
        name=n,
        description=d,
        parameters=dict(
            type="OBJECT", properties={"query": {"type": "STRING"}}, required=["query"]
        ),
    )
    for n, d in [
        ("inventory", "查詢冷藏庫存，query 留空查全部"),
        ("recipes", "以食材和料理偏好搜尋食譜，query 是完整需求"),
        ("missing", "按完整菜名查缺少的食材名稱，query 是菜名"),
    ]
]
