import streamlit as st
import pandas as pd
import plotly.express as px

st.set_page_config(
  page_title="🎲 Data Analyst Salary Dashboard",
  page_icon="📊",
  layout="wide",
)

df = pd.read_csv("https://raw.githubusercontent.com/vqrca/dashboard_salarios_dados/refs/heads/main/dados-imersao-final.csv")

st.sidebar.header("🔎 Filtros")

available_years = sorted(df['ano'].unique())
selected_years = st.sidebar.multiselect('Year:', available_years, default=available_years)

available_seniority = sorted(df['senioridade'].unique())
selected_seniority = st.sidebar.multiselect('Seniority:', available_seniority, default=available_seniority)

available_contracts = sorted(df['contrato'].unique())
selected_contract = st.sidebar.multiselect('Contract type:', available_contracts, default=available_contracts)

available_company_sizes = sorted(df['tamanho_empresa'].unique())
selected_company_size = st.sidebar.multiselect('Company size:', available_company_sizes, default=available_company_sizes)

df_filtered = df[
  (df['ano'].isin(selected_years)) &
  (df['senioridade'].isin(selected_seniority)) &
  (df['contrato'].isin(selected_contract)) &
  (df['tamanho_empresa'].isin(selected_company_size))
]

st.title('🎲 Data Analyst Salary Dashboard')
st.markdown("Explore salary on data analyst area across the last years. Use filters on left to improve our analysis.")

st.subheader("General Metrics (annual salary in USD)")

if df_filtered.empty:
  average_salary, median_salary, max_salary, total_salaries, common_position = 0, 0, 0, 0, ""
else:
  average_salary = df_filtered['usd'].mean()
  median_salary = df_filtered['usd'].median()
  max_salary = df_filtered['usd'].max()
  total_salaries = df_filtered.shape[0]
  common_position = df_filtered['cargo'].mode()[0]

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Average Salary:", f"${average_salary:,.0f}")
col2.metric("Median Salary:", f"${median_salary:,.0f}")
col3.metric("Biggest salary:", f"${max_salary:,.0f}")
col4.metric("Total analyzed salaries:", f" {total_salaries:,.0f}")
col5.metric("Most common position:", f"{common_position}")

st.markdown('---')

st.subheader("Charts")

col_graf1, col_graf2 = st.columns(2)

with col_graf1:
  if df_filtered.empty:
    st.warning("No data available to job create charts")
  else:
    top_jobs = df_filtered.groupby('cargo')['usd'].mean().nlargest(10).sort_values(ascending=True).reset_index()
    job_chart = px.bar(
      top_jobs,
      x='usd',
      y='cargo',
      orientation='h',
      title='Top 10 jobs by average salary',
      labels={'usd': 'Average yearly salary (USD)', 'job': ''}
    )
    job_chart.update_layout(title_x=0.1, yaxis={'categoryorder': 'total ascending'})
    st.plotly_chart(job_chart, use_container_width=True)

with col_graf2:
  if df_filtered.empty:
    st.warning('No data available to create salary distribution chart')
  else:
    histogram_chart = px.histogram(
      df_filtered,
      x='usd',
      nbins=30,
      title='Salary distribution',
      labels={'usd': 'Salary range (USD)', 'count': ''}
    )
    histogram_chart.update_layout(title_x=0.1)
    st.plotly_chart(histogram_chart, use_container_width=True)

col_graf3, col_graf4 = st.columns(2)

with col_graf3:
  if df_filtered.empty:
    st.warning('No data available to create remote count')
  else:
    remote_count = df_filtered['remoto'].value_counts().reset_index()
    remote_count.columns = ['tipo_trabalho', 'quantidade']
    remote_chart = px.pie(
      remote_count,
      names='tipo_trabalho',
      values='quantidade',
      title='Proportion of working model types',
      hole=0.5
    )
    remote_chart.update_traces(textinfo='percent+label')
    remote_chart.update_layout(title_x=0.1)
    st.plotly_chart(remote_chart, use_container_width=True)

# def iso2_to_iso3(code):
#   try:
#     return pycountry.countries.get(alpha_2=code).alpha_3
#   except:
#     return None
# df_filtered['residencia_iso3'] = df_filtered['employee_residence'].apply(iso2_to_iso3)


with col_graf4:
  if df_filtered.empty:
    st.warning('No data available to create salary map')
  else:
    df_df = df_filtered[df_filtered['cargo'] == 'Data Scientist']
    average_ds_country = df_df.groupby('residencia_iso3')['usd'].mean().reset_index()
    country_chart = px.choropleth(
        average_ds_country,
        locations='residencia_iso3',
        color='usd',
        hover_name='residencia_iso3',
        labels={'usd': 'Average Annual Salary (USD)', 'residencia_iso3': 'Country'},
        title='Average Salary for Data Scientist by Country',
    )
    country_chart.update_layout(title=0.1)
    st.plotly_chart(country_chart, use_container_width=True)

st.subheader('Detailed data:')
st.dataframe(df_filtered)

