"""The search engines, driven in one visible Chrome (never headless; robot checks are never solved -
the engine rests with an exponential cooldown).

    browser_session   the Chrome session (profile in cache/chrome_profile, Indian English)
    search_base       BaseSearch: one query -> results, robot-check detection, resting
    ecosia_search     Ecosia (first), market en-in
    google_search     Google (second), gl=IN"""
