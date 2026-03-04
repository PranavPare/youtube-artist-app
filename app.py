import streamlit as st
import plotly.graph_objects as go
from data_fetcher import search_artist, get_top_videos

st.set_page_config(
    page_title='Artist Explorer',
    page_icon='🎬',
    layout='wide'
)

st.title('🎬 YouTube Artist Metadata Explorer')
st.markdown('Search any music artist and explore their YouTube presence.')

# ── Search bar ───────────────────────────────────────────────
artist_name = st.text_input(
    label='Search for an artist',
    placeholder='e.g. Kendrick Lamar, Radiohead, Billie Eilish...'
)

if not artist_name:
    st.info('👆 Type an artist name above to get started!')
    st.stop()

# ── Fetch channel data ───────────────────────────────────────
with st.spinner(f'Looking up {artist_name} on YouTube...'):
    channel = search_artist(artist_name)

if channel is None:
    st.error(f'No YouTube channel found for "{artist_name}". Try a different name!')
    st.stop()

snippet    = channel['snippet']
stats      = channel['statistics']
channel_id = channel['id']

# ── Section 1: Artist Profile ────────────────────────────────
st.header(f"📺 {snippet['title']}")

col1, col2 = st.columns([1, 2])

with col1:
    thumb = snippet.get('thumbnails', {}).get('high', {}).get('url')
    if thumb:
        st.image(thumb, width=220)

with col2:
    subscribers = int(stats.get('subscriberCount', 0))
    total_views = int(stats.get('viewCount', 0))
    video_count = int(stats.get('videoCount', 0))
    country     = snippet.get('country', 'N/A')

    st.markdown(f"**📧 Channel:** {snippet['title']}")
    st.markdown(f"**🌍 Country:** {country}")

    m1, m2, m3 = st.columns(3)
    m1.metric('Subscribers', f'{subscribers:,}')
    m2.metric('Total Views', f'{total_views:,}')
    m3.metric('Videos', f'{video_count:,}')

    desc = snippet.get('description', '')
    if desc:
        with st.expander('📄 About this channel'):
            st.write(desc[:500] + ('...' if len(desc) > 500 else ''))

# ── Section 2: Top Videos ────────────────────────────────────
st.divider()
st.header('🎵 Top Videos by View Count')

with st.spinner('Fetching top videos...'):
    videos = get_top_videos(channel_id)

if not videos:
    st.warning('No videos found for this channel.')
    st.stop()

for i, video in enumerate(videos, 1):
    v_snippet = video['snippet']
    v_stats   = video.get('statistics', {})

    views    = int(v_stats.get('viewCount', 0))
    likes    = int(v_stats.get('likeCount', 0))
    comments = int(v_stats.get('commentCount', 0))
    thumb    = v_snippet['thumbnails']['medium']['url']
    vid_id   = video['id']

    c_num, c_img, c_info = st.columns([0.3, 1.5, 5])

    with c_num:
        st.markdown(f"**#{i}**")
    with c_img:
        st.image(thumb, width=110)
    with c_info:
        st.markdown(f"**{v_snippet['title']}**")
        st.caption(
            f"👁 {views:,} views  •  "
            f"👍 {likes:,} likes  •  "
            f"💬 {comments:,} comments  •  "
            f"📅 {v_snippet['publishedAt'][:10]}"
        )
        st.markdown(f"[▶ Watch on YouTube](https://youtube.com/watch?v={vid_id})")

    st.divider()

# ── Section 3: Engagement Chart ─────────────────────────────
st.header('📊 Video Engagement Chart')

titles   = [v['snippet']['title'][:25] + '...' for v in videos]
views    = [int(v.get('statistics', {}).get('viewCount', 0)) for v in videos]
likes    = [int(v.get('statistics', {}).get('likeCount', 0)) for v in videos]
comments = [int(v.get('statistics', {}).get('commentCount', 0)) for v in videos]

fig = go.Figure()
fig.add_trace(go.Bar(name='Views',    x=titles, y=views,    marker_color='#FF0000'))
fig.add_trace(go.Bar(name='Likes',    x=titles, y=likes,    marker_color='#FF6B6B'))
fig.add_trace(go.Bar(name='Comments', x=titles, y=comments, marker_color='#FFA500'))

fig.update_layout(
    barmode='group',
    xaxis_tickangle=-35,
    plot_bgcolor='#0f0f0f',
    paper_bgcolor='#0f0f0f',
    font_color='white',
    legend=dict(bgcolor='#1a1a1a'),
    height=450,
    margin=dict(b=120)
)
st.plotly_chart(fig, use_container_width=True)

# ── Section 4: Summary Stats ─────────────────────────────────
st.header('📈 Summary')
s1, s2, s3 = st.columns(3)
s1.metric('Total Views (top 10)',    f'{sum(views):,}')
s2.metric('Total Likes (top 10)',    f'{sum(likes):,}')
s3.metric('Avg Views per Video',     f'{sum(views)//len(views):,}')
