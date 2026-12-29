"""Shared catalog UI. Browsing never invokes the agent."""
import streamlit as st
from catalog_data import load_records, filter_products, filter_orders, page_rows
from novamind_ui import apply_style, hero, footer, sidebar_brand

@st.cache_data(show_spinner=False)
def cached_records(kind):
    return load_records(kind)


def render_catalog(kind):
    product_mode = kind == 'products'
    title = 'Product Catalog' if product_mode else 'Order Catalog'
    st.set_page_config(page_title=f'NovaMind AI | {title}',page_icon='📦',layout='wide')
    apply_style(); sidebar_brand()
    hero(title, 'Browse the original synthetic business dataset. Find a record and prepare a question for the AI agent.',eyebrow='NOVAMIND AI / BUSINESS DATA',tags=('Local dataset','Read-only','No inference for browsing'))
    st.sidebar.caption('Catalogs read local JSON snapshots. Gateway and Bedrock are not called by browsing or refreshing.')
    prefix='nm_catalog_'+kind+'_'
    def clear():
        for key in list(st.session_state):
            if key.startswith(prefix): del st.session_state[key]
    a,b=st.columns(2)
    if a.button('Refresh',key=prefix+'refresh',type='primary'):
        cached_records.clear()
    b.button('Clear filters',key=prefix+'clear',on_click=clear)
    try:
        products=cached_records('products')
        records=products if product_mode else cached_records('orders')
        if product_mode:
            a,b,c=st.columns(3)
            a.metric('Products',f'{len(records):,}')
            b.metric('In stock',f'{sum(p["stock"]>0 for p in records.values()):,}')
            c.metric('Out of stock',f'{sum(p["stock"]<=0 for p in records.values()):,}')
        else:
            a,b,c=st.columns(3)
            a.metric('Orders',f'{len(records):,}')
            b.metric('Delivered',f'{sum(o["status"]=="Delivered" for o in records.values()):,}')
            c.metric('Shipped',f'{sum(o["status"]=="Shipped" for o in records.values()):,}')
        st.caption('Synthetic local snapshot — not live retail prices, real customers, or synchronized cloud inventory.')
        def reset_page(): st.session_state[prefix+'page']=1
        query=st.text_input('Search by product ID, name, brand or category' if product_mode else 'Search by order ID, product ID or product name',key=prefix+'query',on_change=reset_page)
        if product_mode:
            a,b,c=st.columns(3)
            category=a.selectbox('Category',['All']+sorted({p['category'] for p in records.values()}),key=prefix+'category',on_change=reset_page)
            brand=b.selectbox('Brand',['All']+sorted({p['brand'] for p in records.values()}),key=prefix+'brand',on_change=reset_page)
            availability=c.selectbox('Availability',['All','In stock','Out of stock'],key=prefix+'availability',on_change=reset_page)
            lo=min(p['price'] for p in records.values()); hi=max(p['price'] for p in records.values())
            if lo<hi:
                price=st.slider('Price range (INR)',lo,hi,(lo,hi),key=prefix+'price',on_change=reset_page)
            else: price=(lo,hi)
            sort=st.selectbox('Sort by',['Product ID','Price: low to high','Price: high to low','Stock: high to low'],key=prefix+'sort',on_change=reset_page)
            rows=filter_products(records,query,category,brand,availability,*price,sort)
        else:
            a,b=st.columns(2)
            status=a.selectbox('Order status',['All']+sorted({o['status'] for o in records.values()}),key=prefix+'status',on_change=reset_page)
            sort=b.selectbox('Sort by',['Order ID','Newest first','Oldest first'],key=prefix+'sort',on_change=reset_page)
            rows=filter_orders(records,products,query,status,sort)
    except (OSError,ValueError,KeyError,TypeError) as exc:
        st.error(f'Cannot read the expected local dataset: {exc}')
        st.info('Check src/lambda_tools/data/products.json and orders.json in the lab folder.')
        footer(); return
    a,b=st.columns(2)
    size=a.selectbox('Records per page',[10,25,50,100],index=1,key=prefix+'size',on_change=reset_page)
    _,page,pages=page_rows(rows,st.session_state.get(prefix+'page',1),size)
    st.session_state[prefix+'page']=page
    page=b.number_input('Page',min_value=1,max_value=pages,step=1,key=prefix+'page')
    visible,page,pages=page_rows(rows,page,size)
    st.caption(f'{len(rows):,} matching records · Page {page:,} of {pages:,}')
    if not visible:
        st.info('No matching records. Try another search or clear the filters.')
        footer(); return
    st.dataframe(visible,hide_index=True,use_container_width=True)
    keyfield='Product ID' if product_mode else 'Order ID'
    options={r[keyfield]:r for r in visible}
    st.subheader('Inspect a record')
    chosen=st.selectbox('Select a record on this page',list(options),format_func=lambda k:f'{k} · {options[k]["Product"]}',key=prefix+'selected')
    row=options[chosen]
    with st.container(border=True):
        st.subheader(row['Product'] if product_mode else chosen)
        st.caption(f'{chosen} · {row["Brand"]} · {row["Category"]}' if product_mode else f'{row["Product ID"]} · {row["Product"]} · {row["Order date"]}')
        a,b,c=st.columns(3)
        if product_mode:
            a.metric('Price',f'₹{row["Price (INR)"]:,}'); b.metric('Stock',row['Stock']); c.metric('Availability',row['Availability'])
            question=f'Check the price and stock availability of product {chosen}.'
        else:
            a.metric('Status',row['Status']); b.metric('Quantity',row['Quantity']); c.metric('Order total',f'₹{row["Total (INR)"]:,}')
            question=f'Track order {chosen}.'
        st.caption('The catalog shows local record fields. The AI agent can access only the existing price, stock and order-status tools.')
        st.code(question,language=None)
        if st.button('Ask AI — prepare question',type='primary',key=prefix+'draft'):
            st.session_state['nm_catalog_question_draft']=question
            st.switch_page('pages/02_Agentic_AI_Chat.py')
        st.caption('Opens a question draft in AI Chat. You must explicitly send it; normal budget and question limits apply.')
    footer()
