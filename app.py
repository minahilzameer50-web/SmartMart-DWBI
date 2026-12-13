import streamlit as st
import pandas as pd
import plotly.express as px
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

st.set_page_config(page_title='SmartMart BI', page_icon='🛒', layout='wide')
st.title('SmartMart | Supermarket Analytics')
st.caption('Data Warehouse & Business Intelligence • MySQL + Streamlit')
password = st.sidebar.text_input('MySQL root password', type='password')
if not password:
    st.info('Enter your local MySQL password in the sidebar to connect.')
    st.stop()
@st.cache_resource
def connect(password):
    return create_engine(URL.create('mysql+pymysql', username='root', password=password, host='127.0.0.1', port=3306, database='smartmart_dw'), pool_pre_ping=True)
engine = connect(password)
@st.cache_data(ttl=300, show_spinner='Loading warehouse data...')
def load(_engine, sql):
    with _engine.connect() as conn:
        return pd.read_sql(text(sql), conn)
try:
    sales = load(engine, '''SELECT f.sales_id,f.order_id,f.customer_id,f.quantity,f.total_sales,f.net_sales,f.estimated_total_cost,f.estimated_profit,f.refund_anomaly,f.signup_anomaly,d.full_date,d.year,d.quarter,d.month,p.product_id,p.product_name,p.category_name,s.store_city,c.customer_city,p.supplier_id FROM Fact_Sales f JOIN Dim_Date d ON f.date_id=d.date_id JOIN Dim_Product p ON f.product_id=p.product_id JOIN Dim_Store s ON f.store_id=s.store_id JOIN Dim_Customer c ON f.customer_id=c.customer_id''')
except Exception:
    st.error('Cannot load MySQL warehouse. Check password, MySQL80 service, database and table names.'); st.stop()
sales['full_date']=pd.to_datetime(sales['full_date'])
page=st.sidebar.radio('Navigation',['Overview','Sales','Products & Customers','Inventory','Suppliers','OLAP','Data Quality'])
def pick(label, values):
    return st.sidebar.multiselect(label,sorted(values.dropna().unique().tolist()))
years=pick('Sales / purchase year',sales.year); cities=pick('Store city',sales.store_city); cats=pick('Category',sales.category_name)
df=sales
for col, vals in [('year',years),('store_city',cities),('category_name',cats)]:
    if vals: df=df[df[col].isin(vals)]
st.caption('Amounts in dataset currency (unverified). Cost, profit, purchase and stock are simulated or estimated. Net revenue uses assumed percentage discounts and recorded refunds.')
def chart(data,x,y,kind='bar',**kwargs):
    fig=(px.line if kind=='line' else px.bar)(data,x=x,y=y,**kwargs)
    st.plotly_chart(fig,use_container_width=True)
def agg(keys):
    return df.groupby(keys,as_index=False).agg(gross_sales=('total_sales','sum'),estimated_net_sales=('net_sales','sum'),estimated_cost=('estimated_total_cost','sum'),estimated_profit=('estimated_profit','sum'),units=('quantity','sum'),orders=('order_id','nunique'))
def report(data,name):
    st.dataframe(data,use_container_width=True,hide_index=True)
    st.download_button('Download '+name,data.to_csv(index=False).encode(),name+'.csv','text/csv',key=name)
if page in ['Overview','Sales']:
    gross=df.total_sales.sum(); net=df.net_sales.sum(); profit=df.estimated_profit.sum()
    for c,(name,val) in zip(st.columns(3),[('Gross revenue',f'{gross:,.0f}'),('Estimated profit',f'{profit:,.2f}'),('Orders with items',f'{df.order_id.nunique():,}')]): c.metric(name,val)
    for c,(name,val) in zip(st.columns(3),[('Purchasing customers',f'{df.customer_id.nunique():,}'),('Units sold',f'{df.quantity.sum():,}'),('Estimated margin',f'{profit/net:.2%}' if net else 'N/A')]): c.metric(name,val)
    monthly=df.assign(period=df.full_date.dt.to_period('M').astype(str)).groupby('period',as_index=False).total_sales.sum()
    chart(monthly,'period','total_sales','line',title='Monthly gross sales')
    st.info('2024 is a partial period; do not compare it directly with complete years.')
    a,b=st.columns(2)
    with a: chart(agg(['store_city']),'store_city','gross_sales',title='City-wise gross sales')
    with b: chart(agg(['year']),'year',['estimated_net_sales','estimated_cost','estimated_profit'],barmode='group',title='Estimated revenue, cost and profit')
    report(agg(['year','month']),'monthly_sales'); report(agg(['year']),'yearly_sales')
elif page=='Products & Customers':
    for keys,name in [(['product_id','product_name'],'Top products'),(['customer_id'],'Top customers'),(['category_name'],'Category performance')]:
        out=agg(keys).sort_values('gross_sales',ascending=False)
        if name.startswith('Top'): out=out.head(10)
        out[keys[-1]]=out[keys[-1]].astype(str)
        chart(out,keys[-1],'gross_sales',title=name); report(out,name)
elif page in ['Inventory','Suppliers']:
    try:
        if page=='Inventory':
            data=load(engine,'''SELECT i.*,p.product_name,p.category_name,s.store_city FROM Fact_Inventory i JOIN Dim_Product p ON i.product_id=p.product_id JOIN Dim_Store s ON i.store_id=s.store_id''')
            st.caption('Simulated inventory snapshot; year filter does not apply.')
        else:
            data=load(engine,'''SELECT f.*,p.category_name,s.store_city,u.country FROM Fact_Purchases f JOIN Dim_Product p ON f.product_id=p.product_id JOIN Dim_Store s ON f.store_id=s.store_id JOIN Dim_Supplier u ON f.supplier_id=u.supplier_id''')
            data['year']=pd.to_datetime(data.purchase_date).dt.year
            if years: data=data[data.year.isin(years)]
    except Exception:
        st.error('Unable to load supplementary tables.'); st.stop()
    for col,vals in [('store_city',cities),('category_name',cats)]:
        if vals: data=data[data[col].isin(vals)]
    if page=='Inventory':
        out=data.groupby('stock_status',as_index=False).agg(records=('inventory_id','count'),stock_units=('stock_quantity','sum'))
        st.metric('Stock combinations requiring attention',int((data.stock_quantity<=data.reorder_level).sum()))
        chart(out,'stock_status','records',title='Simulated stock status'); report(out,'inventory_status'); report(data[data.stock_quantity<=data.reorder_level],'low_stock')
    else:
        out=data.groupby(['supplier_id','country'],as_index=False).agg(purchased_units=('purchase_quantity','sum'),estimated_purchase_cost=('total_purchase_cost','sum')).sort_values('purchased_units',ascending=False)
        chart(out.head(10).assign(supplier_id=lambda x:x.supplier_id.astype(str)),'supplier_id','purchased_units',title='Top suppliers by simulated purchases'); report(out,'supplier_purchases')
elif page=='OLAP':
    op=st.selectbox('OLAP operation',['Cube','Roll-up','Drill-down','Slice','Dice','Pivot'])
    measure=st.selectbox('Measure',['total_sales','net_sales','quantity','estimated_profit','estimated_total_cost','order_id'])
    fn='nunique' if measure=='order_id' else 'sum'
    if measure=='order_id': st.caption('Distinct orders are non-additive across cube cells.')
    if op=='Cube': out=df.groupby(['year','category_name','store_city'])[measure].agg(fn).reset_index()
    elif op=='Roll-up': out=df.groupby('year')[measure].agg(fn).reset_index()
    elif op=='Drill-down': out=df.groupby(['year','quarter','month','full_date'])[measure].agg(fn).reset_index()
    elif op=='Slice':
        options=sorted(df.year.unique()); y=st.selectbox('Year',options) if len(options) else None
        out=df[df.year==y].groupby('category_name')[measure].agg(fn).reset_index()
    elif op=='Dice':
        y=st.multiselect('Years',sorted(df.year.unique())); c=st.multiselect('Cities',sorted(df.store_city.unique())); p=st.multiselect('Categories',sorted(df.category_name.unique())); sub=df
        for col,vals in [('year',y),('store_city',c),('category_name',p)]:
            if vals: sub=sub[sub[col].isin(vals)]
        out=sub.groupby(['year','store_city','category_name'])[measure].agg(fn).reset_index()
    else:
        out=pd.pivot_table(df,index='category_name',columns='store_city',values=measure,aggfunc=fn,fill_value=0)
        if st.checkbox('Rotate cube'): out=out.T
        out=out.reset_index()
    report(out,'olap_'+op.lower())
else:
    st.metric('Refund anomalies',int(df.refund_anomaly.sum())); st.metric('Sales lines before customer signup',int(df.signup_anomaly.sum()))
    report(df[df.refund_anomaly.astype(bool)|df.signup_anomaly.astype(bool)],'quality_flags')
