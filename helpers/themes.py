
# Dark / light theme configurator

dark = {"QPushButton": "#282836", "QPushButton:border": "#353746", "QPushButton:hover": "#3e3e4f", "QMainWindow": "#161720", "text": "white",
        "QScrollArea": "#1e202c", "QScrollArea:border": "#353641", "QScrollArea:handle": "#696969", "QScrollArea:handle:hover": "#808080",
        "BindFrame": "#252837", "Status": "#243831"

}

light = {"QPushButton": "#ededed", "QPushButton:border": "#bababa", "QPushButton:hover": "#c7c7c7", "QMainWindow": "#fafafa", "text": "#050505",
         "QScrollArea": "#d4d4d4", "QScrollArea:border": "#bababa", "QScrollArea:handle": "#696969", "QScrollArea:handle:hover": "#808080",
         "BindFrame": "#cccccc", "Status": "#479451"

}

def get_color(theme, widget):
    if theme.lower() == "dark":
        return dark.get(widget)
    elif theme.lower() == "light":
        return light.get(widget)
    else:
        return "#ffffff"
