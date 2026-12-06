import html
import streamlit as st


PALETTE = {
    "lime":    ("#E4F6B6", "#A5CE39", "#171717"),
    "blue":    ("#DCECFB", "#9FC7ED", "#171717"),
    "green":   ("#E4F6B6", "#A5CE39", "#171717"),
    "orange":  ("#FFE4C7", "#E9AA65", "#171717"),
    "purple":  ("#E6DCFA", "#B6A0E1", "#171717"),
    "pink":    ("#F7DCE8", "#DFA5BE", "#171717"),
    "yellow":  ("#FFF3BD", "#E6CA65", "#171717"),
    "neutral": ("#F0F0EE", "#C9C9C5", "#171717"),
    "black":   ("#171717", "#C5F542", "#FFFFFF")
}


def lab_block(title, content, color="blue"):

    background, accent, text = PALETTE[color]

    safe_title = html.escape(title)

    safe_content = html.escape(content).replace(
        "\n", "<br>"
    )

    markup = (
        f'<div style="background:{background};'
        f'border:1px solid {accent};'
        f'border-radius:20px;'
        f'padding:24px;'
        f'margin:14px 0;'
        f'color:{text};'
        f'line-height:1.75;">'
        f'<div style="font-size:20px;'
        f'font-weight:750;'
        f'letter-spacing:-0.4px;'
        f'margin-bottom:12px;">'
        f'{safe_title}</div>'
        f'<div style="font-size:15px;">'
        f'{safe_content}</div>'
        f'</div>'
    )

    st.markdown(markup, unsafe_allow_html=True)


def lab_header(title, subtitle, category):

    markup = (
        '<div style="background:#171717;'
        'padding:32px;'
        'border-radius:24px;'
        'color:#FFFFFF;'
        'margin-bottom:24px;">'
        '<div style="font-size:12px;'
        'font-weight:700;'
        'letter-spacing:2px;'
        'color:#C5F542;">'
        f'{html.escape(category)}</div>'
        '<div style="font-size:36px;'
        'font-weight:800;'
        'letter-spacing:-1px;'
        'line-height:1.15;'
        'margin:16px 0;">'
        f'{html.escape(title)}</div>'
        '<div style="font-size:16px;'
        'color:#CCCCCC;">'
        f'{html.escape(subtitle)}</div>'
        '<div style="width:65px;'
        'height:6px;'
        'background:#C5F542;'
        'border-radius:10px;'
        'margin-top:24px;"></div>'
        '</div>'
    )

    st.markdown(markup, unsafe_allow_html=True)
