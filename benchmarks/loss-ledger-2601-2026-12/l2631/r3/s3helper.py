def sizes(d, p):
    pg = d["pages"][str(p)]["sizes"]; doc = d["pages"].get("document", {})
    def get(kind):
        return pg.get(kind) if (pg.get(kind) or {}).get("n", 0) >= 6 else doc.get(kind)
    b, h, l = get("black"), get("half"), pg.get("staff_line")
    return dict(Hb=b["height_sp"]["median"], Wb=b["width_sp"]["median"], Hh=(h or b)["height_sp"]["median"], Wh=(h or b)["width_sp"]["median"],
                lt=l["thickness_px"]["median"])
