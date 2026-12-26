"""Chinook Intelligence | Multi-language Executive Dashboard (Streamlit + SQLite + Plotly).

Place this file in the same folder as the Chinook database and run:
    streamlit run app.py
"""

from __future__ import annotations

import sqlite3
from contextlib import closing
from html import escape
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(
    page_title="Chinook Intelligence | Executive Analytics",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Internationalization (i18n)
# ---------------------------------------------------------------------------
LANG_OPTIONS = {
    "English": "en",
    "Português": "pt",
    "Español": "es",
    "Italiano": "it",
    "Deutsch": "de",
}

I18N = {
    "en": {
        "months": ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"],
        "q_prefix": "Q",
        "date_fmt": "%Y-%m-%d",
        "not_specified": "Not specified",
        "loading": "Loading data...",
        "db_not_found": "Chinook database not found. Place a .db or .sqlite file in the same folder as this script.",
        "no_sales": "The database has no recorded sales.",
        "no_data_filter": "No data matches this filter combination.",
        "no_tracks_filter": "No tracks match the current filter.",
        "sidebar_sub": "Revenue, customers, and catalog",
        "language": "Language",
        "year": "Year",
        "genre": "Genre",
        "country": "Country",
        "all": "All",
        "all_periods": "All periods",
        "all_genres": "All genres",
        "all_countries": "All countries",
        "reset_filters": "Reset filters",
        "source": "Source",
        "data_through": "Data through",
        "hero_title": "Revenue & Customer Intelligence",
        "hero_text": "<strong>{genre}</strong> leads with {share:.1f}% of revenue. Top market is <strong>{country}</strong>, at {amount}.",
        "tabs": ["Overview", "Markets", "Customers", "Catalog", "Price simulator"],
        # KPIs
        "kpi_rev": "Revenue",
        "kpi_rev_help": "Sum of unit price x quantity.",
        "kpi_orders": "Orders",
        "kpi_orders_help": "Distinct invoices.",
        "kpi_aov": "Avg. order value",
        "kpi_aov_help": "Calculated only over rows matching the active filters.",
        "kpi_rpc": "Revenue per customer",
        "kpi_rpc_help": "Period average. Not an LTV forecast.",
        "kpi_cust": "Active customers",
        "kpi_cust_help": "Customers with at least one purchase.",
        "kpi_caption": "Delta: {y} vs {py} for matching months (when available). Sparklines: monthly trend in the filtered period.",
        # Segments
        "seg_names": {
            "champions": "Champions",
            "loyal": "Loyal",
            "recent": "Recent",
            "at_risk": "At Risk",
            "hibernating": "Hibernating",
        },
        "seg_actions": {
            "champions": "Reward them with early access and a loyalty program.",
            "loyal": "Increase order value: offer full albums and bundles.",
            "recent": "Encourage a second purchase with recommendations from the same genre.",
            "at_risk": "Re-engage now with support rep outreach and a tailored offer.",
            "hibernating": "Low-cost campaign only; avoid high acquisition spend.",
        },
        # Action cards
        "card_conc": "Concentration",
        "card_conc_detail": "of revenue comes from the top {n} customers (20% of base).",
        "card_conc_action": "Monitor these accounts closely.",
        "card_risk": "At-risk customers",
        "card_risk_detail": "customers, totaling {amount} in this period.",
        "card_idle": "Idle catalog",
        "card_idle_detail": "of tracks have never sold (all-time history).",
        "card_idle_action": "Test bundles before delisting tracks.",
        # Overview
        "group_by": "Group by",
        "grains": {"month": "Month", "quarter": "Quarter", "year": "Year"},
        "ranking_items": "Ranking items",
        "moving_avg": "3-month moving avg.",
        "avg": "Avg.",
        "peak": "Peak",
        "rev_trend": "Revenue trend",
        "rev_trend_note": "Drag to zoom into a range; double-click to reset.",
        "top_genres": "Top {n} genres",
        "top_artists": "Top {n} artists",
        "of_total": "of total",
        "seasonality": "Seasonality",
        "seasonality_note": "Values in USD. Lighter cells indicate higher monthly revenue.",
        # Markets
        "map_proj": "Map projection",
        "map_flat": "Flat",
        "map_globe": "Globe",
        "rev_by_country": "Revenue by country",
        "rev_by_country_note": "Drag to pan or rotate; scroll to zoom.",
        "top_markets": "Top 10 markets",
        "rev_by_rep": "Revenue by support rep",
        "market_breakdown": "Market breakdown",
        "col_country": "Country",
        "col_revenue": "Revenue",
        "col_customers": "Customers",
        "col_orders": "Orders",
        "col_per_cust": "Revenue / customer",
        # Customers
        "cust_by_rfm": "Customers by RFM segment",
        "rev_by_rfm": "Revenue by RFM segment",
        "highlight_seg": "Highlight segment",
        "days_since": "Days since last purchase",
        "days_since_short": "days since last order",
        "rev_usd": "Revenue (USD)",
        "orders_lower": "orders",
        "rec_vs_mon": "Recency vs. monetary value",
        "rec_vs_mon_note": "Larger bubble = more orders. Dotted lines = medians.",
        "cum_rev": "Cumulative revenue",
        "pareto_hover": "%{x:.0f}% of customers = %{y:.1f}% of revenue",
        "pareto_annot": "{c:.0f}% of customers: {r:.0f}% of revenue",
        "pareto_x": "% of customers (highest to lowest)",
        "pareto_y": "% of cumulative revenue",
        "pareto_title": "Revenue concentration (Pareto)",
        "pareto_note": "Dashed line represents equal distribution.",
        "cohort_title": "Quarterly cohort retention",
        "cohort_note": "% of customers who purchased again. Uses full history (ignores year filter), respecting genre and country filters.",
        "cohort_hover": "<b>Cohort %{y}</b>, %{x}<br>%{z:.0f}% retained",
        "action_list": "Action list",
        "segment": "Segment",
        "search_cust": "Search customer",
        "search_cust_ph": "Name or email",
        "cust_caption": "{n} customer(s). R, F, and M range from 1 (low) to 5 (high).",
        "col_customer": "Customer",
        "col_email": "Email",
        "col_recency": "Recency (days)",
        "dl_rfm": "Download list (CSV)",
        "csv_rfm": "customers_rfm.csv",
        # Catalog
        "cat_note": "All-time history. Only the genre filter applies here.",
        "cat_tracks": "Catalog tracks",
        "cat_unsold": "Unsold tracks",
        "cat_sell": "Sell-through",
        "cat_orphans": "Artists without albums",
        "sell_top12": "Sell-through across top 12 genres",
        "sell_top12_note": "Share of tracks with at least one sale.",
        "sold_lower": "sold",
        "avg_rev_price": "Average revenue per track by price tier",
        "unit_price": "Unit price",
        "price_label": "Price",
        "per_track": "per track",
        "tracks_lower": "tracks",
        "audit": "Audit",
        "search_track": "Search track, artist, or album",
        "unsold_caption": "{n} unsold track(s).",
        "col_unsold": "Unsold track",
        "col_artist": "Artist",
        "col_album": "Album",
        "col_genre": "Genre",
        "col_price": "Price",
        "col_orphan": "Artist without album",
        "dl_unsold": "Download unsold tracks (CSV)",
        "csv_unsold": "unsold_tracks.csv",
        # Simulator
        "sim_note": "Hypothetical scenario. Elasticity is a user assumption, not estimated from the database.",
        "price_change": "Price change (%)",
        "price_resp": "Customer price response",
        "price_resp_help": "-2.0 means: +10% price reduces volume by 20%.",
        "profiles": {
            "Low sensitivity (-0.5)": -0.5,
            "Unit elastic (-1.0)": -1.0,
            "High sensitivity (-2.0)": -2.0,
        },
        "default_profile": "Unit elastic (-1.0)",
        "hist_rev": "Historical revenue",
        "sim_rev": "Simulated revenue",
        "est_vol": "Estimated volume",
        "scen_sel": "Selected scenario",
        "scen_no_react": "No demand reaction",
        "curr_rev": "Current revenue",
        "sim_title": "Revenue sensitivity to price",
        "sim_info": "Under this assumption, peak revenue between -30% and +50% occurs at a {best:+d}% price change. Validate with a live experiment before rolling out.",
    },
    "pt": {
        "months": ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"],
        "q_prefix": "T",
        "date_fmt": "%d/%m/%Y",
        "not_specified": "Não informado",
        "loading": "Carregando dados…",
        "db_not_found": "Banco Chinook não encontrado. Coloque o arquivo .db ou .sqlite na mesma pasta deste script.",
        "no_sales": "O banco não tem vendas registradas.",
        "no_data_filter": "Nenhum dado para essa combinação de filtros.",
        "no_tracks_filter": "Sem faixas para o filtro atual.",
        "sidebar_sub": "Receita, clientes e catálogo",
        "language": "Idioma",
        "year": "Ano",
        "genre": "Gênero",
        "country": "País",
        "all": "Todos",
        "all_periods": "Todo o período",
        "all_genres": "Todos os gêneros",
        "all_countries": "Todos os países",
        "reset_filters": "Limpar filtros",
        "source": "Base",
        "data_through": "Dados até",
        "hero_title": "Receita e Inteligência de Clientes",
        "hero_text": "<strong>{genre}</strong> lidera com {share:.1f}% da receita. O principal mercado é <strong>{country}</strong>, com {amount}.",
        "tabs": ["Visão geral", "Mercados", "Clientes", "Catálogo", "Simulador de preço"],
        "kpi_rev": "Receita",
        "kpi_rev_help": "Soma de preço x quantidade.",
        "kpi_orders": "Pedidos",
        "kpi_orders_help": "Faturas distintas.",
        "kpi_aov": "Ticket médio",
        "kpi_aov_help": "Considera somente os itens que passam pelos filtros.",
        "kpi_rpc": "Receita por cliente",
        "kpi_rpc_help": "Média no período. Não é uma projeção de LTV.",
        "kpi_cust": "Clientes ativos",
        "kpi_cust_help": "Clientes com pelo menos uma compra.",
        "kpi_caption": "Variação: {y} contra {py}, nos mesmos meses (quando há dados). Linhas: evolução mensal no período filtrado.",
        "seg_names": {
            "champions": "Campeões",
            "loyal": "Leais",
            "recent": "Recentes",
            "at_risk": "Em risco",
            "hibernating": "Adormecidos",
        },
        "seg_actions": {
            "champions": "Recompensar: acesso antecipado e programa de fidelidade.",
            "loyal": "Aumentar o ticket: ofereça álbuns completos e combos.",
            "recent": "Estimular a segunda compra com recomendações do mesmo gênero.",
            "at_risk": "Reativar agora com contato do representante e oferta personalizada.",
            "hibernating": "Campanha de baixo custo; não priorizar investimento alto.",
        },
        "card_conc": "Concentração",
        "card_conc_detail": "da receita vem dos {n} maiores clientes (20% da base).",
        "card_conc_action": "Acompanhe essas contas de perto.",
        "card_risk": "Clientes em risco",
        "card_risk_detail": "clientes, somando {amount} no período.",
        "card_idle": "Catálogo parado",
        "card_idle_detail": "das faixas nunca foram vendidas (todo o histórico).",
        "card_idle_action": "Teste combos antes de retirar itens do catálogo.",
        "group_by": "Agrupar por",
        "grains": {"month": "Mês", "quarter": "Trimestre", "year": "Ano"},
        "ranking_items": "Itens nos rankings",
        "moving_avg": "Média móvel (3 meses)",
        "avg": "Média",
        "peak": "Pico",
        "rev_trend": "Evolução da receita",
        "rev_trend_note": "Arraste para ampliar um período e dê dois cliques para voltar.",
        "top_genres": "Top {n} gêneros",
        "top_artists": "Top {n} artistas",
        "of_total": "do total",
        "seasonality": "Sazonalidade",
        "seasonality_note": "Valores em USD. Quanto mais claro, maior a receita do mês.",
        "map_proj": "Visualização do mapa",
        "map_flat": "Plano",
        "map_globe": "Globo",
        "rev_by_country": "Receita por país",
        "rev_by_country_note": "Arraste para mover ou girar; use a rolagem do mouse para aproximar.",
        "top_markets": "Top 10 mercados",
        "rev_by_rep": "Receita por representante de suporte",
        "market_breakdown": "Detalhe por mercado",
        "col_country": "País",
        "col_revenue": "Receita",
        "col_customers": "Clientes",
        "col_orders": "Pedidos",
        "col_per_cust": "Receita / cliente",
        "cust_by_rfm": "Clientes por segmento RFM",
        "rev_by_rfm": "Receita por segmento RFM",
        "highlight_seg": "Destacar segmento",
        "days_since": "Dias desde a última compra",
        "days_since_short": "dias sem comprar",
        "rev_usd": "Receita (USD)",
        "orders_lower": "pedidos",
        "rec_vs_mon": "Recência x valor",
        "rec_vs_mon_note": "Bolha maior = mais pedidos. Linhas pontilhadas = medianas.",
        "cum_rev": "Receita acumulada",
        "pareto_hover": "%{x:.0f}% dos clientes = %{y:.1f}% da receita",
        "pareto_annot": "{c:.0f}% dos clientes: {r:.0f}% da receita",
        "pareto_x": "% de clientes (do maior para o menor)",
        "pareto_y": "% da receita acumulada",
        "pareto_title": "Concentração de receita (Pareto)",
        "pareto_note": "A linha tracejada seria a receita dividida por igual.",
        "cohort_title": "Retenção por coorte trimestral",
        "cohort_note": "% de clientes que voltaram a comprar. Usa todo o histórico (ignora o filtro de ano), respeitando gênero e país.",
        "cohort_hover": "<b>Coorte %{y}</b>, %{x}<br>%{z:.0f}% compraram",
        "action_list": "Lista de ação",
        "segment": "Segmento",
        "search_cust": "Buscar cliente",
        "search_cust_ph": "Nome ou e-mail",
        "cust_caption": "{n} cliente(s). R, F e M vão de 1 (baixo) a 5 (alto).",
        "col_customer": "Cliente",
        "col_email": "E-mail",
        "col_recency": "Recência (dias)",
        "dl_rfm": "Baixar lista (CSV)",
        "csv_rfm": "clientes_rfm.csv",
        "cat_note": "Todo o histórico. Apenas o filtro de gênero se aplica aqui.",
        "cat_tracks": "Faixas no catálogo",
        "cat_unsold": "Faixas sem venda",
        "cat_sell": "Sell-through",
        "cat_orphans": "Artistas sem álbum",
        "sell_top12": "Sell-through nos 12 maiores gêneros",
        "sell_top12_note": "Percentual das faixas com pelo menos uma venda.",
        "sold_lower": "vendidas",
        "avg_rev_price": "Receita média por faixa, por nível de preço",
        "unit_price": "Preço unitário",
        "price_label": "Preço",
        "per_track": "por faixa",
        "tracks_lower": "faixas",
        "audit": "Auditoria",
        "search_track": "Buscar faixa, artista ou álbum",
        "unsold_caption": "{n} faixa(s) sem venda.",
        "col_unsold": "Faixa sem venda",
        "col_artist": "Artista",
        "col_album": "Álbum",
        "col_genre": "Gênero",
        "col_price": "Preço",
        "col_orphan": "Artista sem álbum",
        "dl_unsold": "Baixar faixas sem venda (CSV)",
        "csv_unsold": "faixas_sem_venda.csv",
        "sim_note": "Cenário hipotético. A elasticidade é uma premissa sua: ela não é estimada a partir do banco.",
        "price_change": "Variação de preço (%)",
        "price_resp": "Como o cliente reage ao preço",
        "price_resp_help": "-2,0 significa: preço +10% reduz o volume em 20%.",
        "profiles": {
            "Pouco sensível (-0,5)": -0.5,
            "Proporcional (-1,0)": -1.0,
            "Muito sensível (-2,0)": -2.0,
        },
        "default_profile": "Proporcional (-1,0)",
        "hist_rev": "Receita histórica",
        "sim_rev": "Receita simulada",
        "est_vol": "Volume estimado",
        "scen_sel": "Cenário escolhido",
        "scen_no_react": "Sem reação da demanda",
        "curr_rev": "Receita atual",
        "sim_title": "Sensibilidade da receita ao preço",
        "sim_info": "Nesta premissa, a maior receita entre -30% e +50% ocorre com variação de {best:+d}% no preço. Valide com um teste real antes de aplicar.",
    },
    "es": {
        "months": ["Ene", "Feb", "Mar", "Abr", "May", "Jun", "Jul", "Ago", "Sep", "Oct", "Nov", "Dic"],
        "q_prefix": "T",
        "date_fmt": "%d/%m/%Y",
        "not_specified": "No especificado",
        "loading": "Cargando datos...",
        "db_not_found": "Base de datos Chinook no encontrada. Coloca el archivo .db o .sqlite en la misma carpeta que este script.",
        "no_sales": "La base de datos no tiene ventas registradas.",
        "no_data_filter": "No hay datos para esta combinación de filtros.",
        "no_tracks_filter": "No hay pistas para el filtro actual.",
        "sidebar_sub": "Ingresos, clientes y catálogo",
        "language": "Idioma",
        "year": "Año",
        "genre": "Género",
        "country": "País",
        "all": "Todos",
        "all_periods": "Todo el período",
        "all_genres": "Todos los géneros",
        "all_countries": "Todos los países",
        "reset_filters": "Limpiar filtros",
        "source": "Base",
        "data_through": "Datos hasta",
        "hero_title": "Ingresos e Inteligencia de Clientes",
        "hero_text": "<strong>{genre}</strong> lidera con {share:.1f}% de los ingresos. El principal mercado es <strong>{country}</strong>, con {amount}.",
        "tabs": ["Resumen", "Mercados", "Clientes", "Catálogo", "Simulador de precio"],
        "kpi_rev": "Ingresos",
        "kpi_rev_help": "Suma de precio unitario x cantidad.",
        "kpi_orders": "Pedidos",
        "kpi_orders_help": "Facturas distintas.",
        "kpi_aov": "Ticket promedio",
        "kpi_aov_help": "Considera solo los ítems que pasan los filtros.",
        "kpi_rpc": "Ingresos por cliente",
        "kpi_rpc_help": "Promedio del período. No es una proyección de LTV.",
        "kpi_cust": "Clientes activos",
        "kpi_cust_help": "Clientes con al menos una compra.",
        "kpi_caption": "Variación: {y} vs {py} en los mismos meses (cuando hay datos). Líneas: evolución mensual en el período filtrado.",
        "seg_names": {
            "champions": "Campeones",
            "loyal": "Leales",
            "recent": "Recientes",
            "at_risk": "En riesgo",
            "hibernating": "Dormidos",
        },
        "seg_actions": {
            "champions": "Recompensar: acceso anticipado y programa de fidelización.",
            "loyal": "Aumentar el ticket: ofrece álbumes completos y combos.",
            "recent": "Impulsar la segunda compra con recomendaciones del mismo género.",
            "at_risk": "Reactivar ahora con contacto del representante y oferta personalizada.",
            "hibernating": "Campaña de bajo costo; no priorizar alta inversión.",
        },
        "card_conc": "Concentración",
        "card_conc_detail": "de los ingresos proviene de los {n} mayores clientes (20% de la base).",
        "card_conc_action": "Sigue estas cuentas de cerca.",
        "card_risk": "Clientes en riesgo",
        "card_risk_detail": "clientes, sumando {amount} en este período.",
        "card_idle": "Catálogo inactivo",
        "card_idle_detail": "de las pistas nunca se vendieron (histórico completo).",
        "card_idle_action": "Prueba combos antes de retirar ítems del catálogo.",
        "group_by": "Agrupar por",
        "grains": {"month": "Mes", "quarter": "Trimestre", "year": "Año"},
        "ranking_items": "Ítems en rankings",
        "moving_avg": "Media móvil (3 meses)",
        "avg": "Promedio",
        "peak": "Pico",
        "rev_trend": "Evolución de ingresos",
        "rev_trend_note": "Arrastra para acercar un período; doble clic para restablecer.",
        "top_genres": "Top {n} géneros",
        "top_artists": "Top {n} artistas",
        "of_total": "del total",
        "seasonality": "Estacionalidad",
        "seasonality_note": "Valores en USD. Cuanto más claro, mayores ingresos del mes.",
        "map_proj": "Proyección del mapa",
        "map_flat": "Plano",
        "map_globe": "Globo",
        "rev_by_country": "Ingresos por país",
        "rev_by_country_note": "Arrastra para mover o girar; usa la rueda del ratón para acercar.",
        "top_markets": "Top 10 mercados",
        "rev_by_rep": "Ingresos por representante",
        "market_breakdown": "Detalle por mercado",
        "col_country": "País",
        "col_revenue": "Ingresos",
        "col_customers": "Clientes",
        "col_orders": "Pedidos",
        "col_per_cust": "Ingresos / cliente",
        "cust_by_rfm": "Clientes por segmento RFM",
        "rev_by_rfm": "Ingresos por segmento RFM",
        "highlight_seg": "Destacar segmento",
        "days_since": "Días desde la última compra",
        "days_since_short": "días sin comprar",
        "rev_usd": "Ingresos (USD)",
        "orders_lower": "pedidos",
        "rec_vs_mon": "Recencia vs valor",
        "rec_vs_mon_note": "Burbuja mayor = más pedidos. Líneas punteadas = medianas.",
        "cum_rev": "Ingresos acumulados",
        "pareto_hover": "%{x:.0f}% de los clientes = %{y:.1f}% de los ingresos",
        "pareto_annot": "{c:.0f}% de clientes: {r:.0f}% de ingresos",
        "pareto_x": "% de clientes (de mayor a menor)",
        "pareto_y": "% de ingresos acumulados",
        "pareto_title": "Concentración de ingresos (Pareto)",
        "pareto_note": "La línea discontinua representa una distribución equitativa.",
        "cohort_title": "Retención por cohorte trimestral",
        "cohort_note": "% de clientes que volvieron a comprar. Usa todo el histórico (ignora filtro de año), respetando género y país.",
        "cohort_hover": "<b>Cohorte %{y}</b>, %{x}<br>%{z:.0f}% compraron",
        "action_list": "Lista de acción",
        "segment": "Segmento",
        "search_cust": "Buscar cliente",
        "search_cust_ph": "Nombre o correo",
        "cust_caption": "{n} cliente(s). R, F y M van de 1 (bajo) a 5 (alto).",
        "col_customer": "Cliente",
        "col_email": "Correo",
        "col_recency": "Recencia (días)",
        "dl_rfm": "Descargar lista (CSV)",
        "csv_rfm": "clientes_rfm.csv",
        "cat_note": "Todo el histórico. Solo aplica el filtro de género aquí.",
        "cat_tracks": "Pistas en catálogo",
        "cat_unsold": "Pistas sin venta",
        "cat_sell": "Sell-through",
        "cat_orphans": "Artistas sin álbum",
        "sell_top12": "Sell-through en los 12 mayores géneros",
        "sell_top12_note": "Porcentaje de pistas con al menos una venta.",
        "sold_lower": "vendidas",
        "avg_rev_price": "Ingreso medio por pista según nivel de precio",
        "unit_price": "Precio unitario",
        "price_label": "Precio",
        "per_track": "por pista",
        "tracks_lower": "pistas",
        "audit": "Auditoría",
        "search_track": "Buscar pista, artista o álbum",
        "unsold_caption": "{n} pista(s) sin venta.",
        "col_unsold": "Pista sin venta",
        "col_artist": "Artista",
        "col_album": "Álbum",
        "col_genre": "Género",
        "col_price": "Precio",
        "col_orphan": "Artista sin álbum",
        "dl_unsold": "Descargar pistas sin venta (CSV)",
        "csv_unsold": "pistas_sin_venta.csv",
        "sim_note": "Escenario hipotético. La elasticidad es un supuesto tuyo, no se estima desde la base de datos.",
        "price_change": "Variación de precio (%)",
        "price_resp": "Cómo reacciona el cliente al precio",
        "price_resp_help": "-2,0 significa: +10% en precio reduce el volumen en 20%.",
        "profiles": {
            "Poca sensibilidad (-0,5)": -0.5,
            "Proporcional (-1,0)": -1.0,
            "Alta sensibilidad (-2,0)": -2.0,
        },
        "default_profile": "Proporcional (-1,0)",
        "hist_rev": "Ingresos históricos",
        "sim_rev": "Ingresos simulados",
        "est_vol": "Volumen estimado",
        "scen_sel": "Escenario elegido",
        "scen_no_react": "Sin reacción de demanda",
        "curr_rev": "Ingresos actuales",
        "sim_title": "Sensibilidad de ingresos al precio",
        "sim_info": "Bajo este supuesto, el mayor ingreso entre -30% y +50% ocurre con una variación de {best:+d}% en el precio. Valida con una prueba real antes de aplicar.",
    },
    "it": {
        "months": ["Gen", "Feb", "Mar", "Apr", "Mag", "Giu", "Lug", "Ago", "Set", "Ott", "Nov", "Dic"],
        "q_prefix": "T",
        "date_fmt": "%d/%m/%Y",
        "not_specified": "Non specificato",
        "loading": "Caricamento dati...",
        "db_not_found": "Database Chinook non trovato. Inserisci il file .db o .sqlite nella stessa cartella di questo script.",
        "no_sales": "Il database non contiene vendite registrate.",
        "no_data_filter": "Nessun dato per questa combinazione di filtri.",
        "no_tracks_filter": "Nessun brano per il filtro attuale.",
        "sidebar_sub": "Ricavi, clienti e catalogo",
        "language": "Lingua",
        "year": "Anno",
        "genre": "Genere",
        "country": "Paese",
        "all": "Tutti",
        "all_periods": "Tutto il periodo",
        "all_genres": "Tutti i generi",
        "all_countries": "Tutti i paesi",
        "reset_filters": "Reimposta filtri",
        "source": "Fonte",
        "data_through": "Dati al",
        "hero_title": "Ricavi e Intelligence Clienti",
        "hero_text": "<strong>{genre}</strong> guida con il {share:.1f}% dei ricavi. Il mercato principale è <strong>{country}</strong>, con {amount}.",
        "tabs": ["Panoramica", "Mercati", "Clienti", "Catalogo", "Simulatore di prezzo"],
        "kpi_rev": "Ricavi",
        "kpi_rev_help": "Somma di prezzo unitario x quantità.",
        "kpi_orders": "Ordini",
        "kpi_orders_help": "Fatture distinte.",
        "kpi_aov": "Scontrino medio",
        "kpi_aov_help": "Calcolato solo sugli articoli che soddisfano i filtri.",
        "kpi_rpc": "Ricavo per cliente",
        "kpi_rpc_help": "Media del periodo. Non è una previsione LTV.",
        "kpi_cust": "Clienti attivi",
        "kpi_cust_help": "Clienti con almeno un acquisto.",
        "kpi_caption": "Variazione: {y} vs {py} negli stessi mesi (se disponibili). Linee: andamento mensile nel periodo filtrato.",
        "seg_names": {
            "champions": "Campioni",
            "loyal": "Fedeli",
            "recent": "Recenti",
            "at_risk": "A rischio",
            "hibernating": "Dormienti",
        },
        "seg_actions": {
            "champions": "Premia: accesso anticipato e programma fedeltà.",
            "loyal": "Aumenta lo scontrino: offri album completi e bundle.",
            "recent": "Incentiva il secondo acquisto con consigli dello stesso genere.",
            "at_risk": "Riattiva ora con contatto del referente e offerta su misura.",
            "hibernating": "Campagna a basso costo; evita investimenti elevati.",
        },
        "card_conc": "Concentrazione",
        "card_conc_detail": "dei ricavi proviene dai {n} clienti migliori (20% della base).",
        "card_conc_action": "Monitora questi account da vicino.",
        "card_risk": "Clienti a rischio",
        "card_risk_detail": "clienti, per un totale di {amount} nel periodo.",
        "card_idle": "Catalogo fermo",
        "card_idle_detail": "dei brani non è mai stato venduto (storico completo).",
        "card_idle_action": "Testa bundle prima di rimuovere brani dal catalogo.",
        "group_by": "Raggruppa per",
        "grains": {"month": "Mese", "quarter": "Trimestre", "year": "Anno"},
        "ranking_items": "Elementi in classifica",
        "moving_avg": "Media mobile (3 mesi)",
        "avg": "Media",
        "peak": "Picco",
        "rev_trend": "Andamento ricavi",
        "rev_trend_note": "Trascina per ingrandire un periodo; doppio clic per ripristinare.",
        "top_genres": "Top {n} generi",
        "top_artists": "Top {n} artisti",
        "of_total": "del totale",
        "seasonality": "Stagionalità",
        "seasonality_note": "Valori in USD. Celle più chiare indicano ricavi mensili maggiori.",
        "map_proj": "Proiezione mappa",
        "map_flat": "Piatta",
        "map_globe": "Globo",
        "rev_by_country": "Ricavi per paese",
        "rev_by_country_note": "Trascina per spostare o ruotare; scorri per ingrandire.",
        "top_markets": "Top 10 mercati",
        "rev_by_rep": "Ricavi per referente supporto",
        "market_breakdown": "Dettaglio per mercato",
        "col_country": "Paese",
        "col_revenue": "Ricavi",
        "col_customers": "Clienti",
        "col_orders": "Ordini",
        "col_per_cust": "Ricavi / cliente",
        "cust_by_rfm": "Clienti per segmento RFM",
        "rev_by_rfm": "Ricavi per segmento RFM",
        "highlight_seg": "Evidenzia segmento",
        "days_since": "Giorni dall'ultimo acquisto",
        "days_since_short": "giorni senza acquisti",
        "rev_usd": "Ricavi (USD)",
        "orders_lower": "ordini",
        "rec_vs_mon": "Recency vs valore",
        "rec_vs_mon_note": "Bolla più grande = più ordini. Linee tratteggiate = mediane.",
        "cum_rev": "Ricavi cumulati",
        "pareto_hover": "%{x:.0f}% dei clienti = %{y:.1f}% dei ricavi",
        "pareto_annot": "{c:.0f}% dei clienti: {r:.0f}% dei ricavi",
        "pareto_x": "% clienti (dal più alto al più basso)",
        "pareto_y": "% ricavi cumulati",
        "pareto_title": "Concentrazione ricavi (Pareto)",
        "pareto_note": "La linea tratteggiata rappresenta una distribuzione equa.",
        "cohort_title": "Retention per coorte trimestrale",
        "cohort_note": "% di clienti tornati ad acquistare. Usa lo storico completo (ignora il filtro anno), rispettando genere e paese.",
        "cohort_hover": "<b>Coorte %{y}</b>, %{x}<br>%{z:.0f}% trattenuti",
        "action_list": "Lista azioni",
        "segment": "Segmento",
        "search_cust": "Cerca cliente",
        "search_cust_ph": "Nome o email",
        "cust_caption": "{n} cliente/i. R, F e M vanno da 1 (basso) a 5 (alto).",
        "col_customer": "Cliente",
        "col_email": "Email",
        "col_recency": "Recency (giorni)",
        "dl_rfm": "Scarica lista (CSV)",
        "csv_rfm": "clienti_rfm.csv",
        "cat_note": "Storico completo. Qui si applica solo il filtro genere.",
        "cat_tracks": "Brani in catalogo",
        "cat_unsold": "Brani invenduti",
        "cat_sell": "Sell-through",
        "cat_orphans": "Artisti senza album",
        "sell_top12": "Sell-through nei 12 generi principali",
        "sell_top12_note": "Quota di brani con almeno una vendita.",
        "sold_lower": "venduti",
        "avg_rev_price": "Ricavo medio per brano per fascia di prezzo",
        "unit_price": "Prezzo unitario",
        "price_label": "Prezzo",
        "per_track": "per brano",
        "tracks_lower": "brani",
        "audit": "Audit",
        "search_track": "Cerca brano, artista o album",
        "unsold_caption": "{n} brano/i invenduto/i.",
        "col_unsold": "Brano invenduto",
        "col_artist": "Artista",
        "col_album": "Album",
        "col_genre": "Genere",
        "col_price": "Prezzo",
        "col_orphan": "Artista senza album",
        "dl_unsold": "Scarica brani invenduti (CSV)",
        "csv_unsold": "brani_invenduti.csv",
        "sim_note": "Scenario ipotetico. L'elasticità è un'ipotesi dell'utente, non stimata dal database.",
        "price_change": "Variazione prezzo (%)",
        "price_resp": "Reazione del cliente al prezzo",
        "price_resp_help": "-2,0 significa: +10% prezzo riduce il volume del 20%.",
        "profiles": {
            "Bassa sensibilità (-0,5)": -0.5,
            "Proporzionale (-1,0)": -1.0,
            "Alta sensibilità (-2,0)": -2.0,
        },
        "default_profile": "Proporzionale (-1,0)",
        "hist_rev": "Ricavi storici",
        "sim_rev": "Ricavi simulati",
        "est_vol": "Volume stimato",
        "scen_sel": "Scenario scelto",
        "scen_no_react": "Nessuna reazione domanda",
        "curr_rev": "Ricavi attuali",
        "sim_title": "Sensibilità ricavi al prezzo",
        "sim_info": "Con questa ipotesi, il picco di ricavi tra -30% e +50% si verifica con una variazione del {best:+d}% del prezzo. Valida con un test reale prima di applicare.",
    },
    "de": {
        "months": ["Jan", "Feb", "Mär", "Apr", "Mai", "Jun", "Jul", "Aug", "Sep", "Okt", "Nov", "Dez"],
        "q_prefix": "Q",
        "date_fmt": "%d.%m.%Y",
        "not_specified": "Nicht angegeben",
        "loading": "Daten werden geladen...",
        "db_not_found": "Chinook-Datenbank nicht gefunden. Lege die .db- oder .sqlite-Datei in denselben Ordner wie dieses Skript.",
        "no_sales": "Die Datenbank enthält keine Verkaufsdaten.",
        "no_data_filter": "Keine Daten für diese Filterkombination.",
        "no_tracks_filter": "Keine Titel für den aktuellen Filter.",
        "sidebar_sub": "Umsatz, Kunden und Katalog",
        "language": "Sprache",
        "year": "Jahr",
        "genre": "Genre",
        "country": "Land",
        "all": "Alle",
        "all_periods": "Gesamter Zeitraum",
        "all_genres": "Alle Genres",
        "all_countries": "Alle Länder",
        "reset_filters": "Filter zurücksetzen",
        "source": "Quelle",
        "data_through": "Daten bis",
        "hero_title": "Umsatz- & Kundenintelligenz",
        "hero_text": "<strong>{genre}</strong> führt mit {share:.1f}% des Umsatzes. Größter Markt ist <strong>{country}</strong> mit {amount}.",
        "tabs": ["Übersicht", "Märkte", "Kunden", "Katalog", "Preissimulator"],
        "kpi_rev": "Umsatz",
        "kpi_rev_help": "Summe aus Stückpreis x Menge.",
        "kpi_orders": "Bestellungen",
        "kpi_orders_help": "Eindeutige Rechnungen.",
        "kpi_aov": "Ø Bestellwert",
        "kpi_aov_help": "Nur für Einträge berechnet, die den Filtern entsprechen.",
        "kpi_rpc": "Umsatz pro Kunde",
        "kpi_rpc_help": "Periodendurchschnitt. Keine LTV-Prognose.",
        "kpi_cust": "Aktive Kunden",
        "kpi_cust_help": "Kunden mit mindestens einem Kauf.",
        "kpi_caption": "Abweichung: {y} vs {py} für gleiche Monate (falls vorhanden). Sparklines: monatlicher Trend im gefilterten Zeitraum.",
        "seg_names": {
            "champions": "Champions",
            "loyal": "Loyal",
            "recent": "Neu",
            "at_risk": "Gefährdet",
            "hibernating": "Inaktiv",
        },
        "seg_actions": {
            "champions": "Belohnen: Frühzugang und Treueprogramm anbieten.",
            "loyal": "Warenkorb erhöhen: komplette Alben und Bundles anbieten.",
            "recent": "Zweiten Kauf mit Empfehlungen im selben Genre fördern.",
            "at_risk": "Jetzt reaktivieren mit persönlichem Kontakt und Angebot.",
            "hibernating": "Kostengünstige Kampagne; keine hohen Ausgaben priorisieren.",
        },
        "card_conc": "Konzentration",
        "card_conc_detail": "des Umsatzes stammt von den Top-{n}-Kunden (20% der Basis).",
        "card_conc_action": "Diese Konten genau beobachten.",
        "card_risk": "Gefährdete Kunden",
        "card_risk_detail": "Kunden mit insgesamt {amount} in diesem Zeitraum.",
        "card_idle": "Ungenutzter Katalog",
        "card_idle_detail": "der Titel wurde noch nie verkauft (gesamte Historie).",
        "card_idle_action": "Bundles testen, bevor Titel entfernt werden.",
        "group_by": "Gruppieren nach",
        "grains": {"month": "Monat", "quarter": "Quartal", "year": "Jahr"},
        "ranking_items": "Einträge im Ranking",
        "moving_avg": "Gleitender Ø (3 Monate)",
        "avg": "Ø",
        "peak": "Spitze",
        "rev_trend": "Umsatzentwicklung",
        "rev_trend_note": "Ziehen zum Zoomen; Doppelklick zum Zurücksetzen.",
        "top_genres": "Top {n} Genres",
        "top_artists": "Top {n} Künstler",
        "of_total": "vom Gesamtumsatz",
        "seasonality": "Saisonalität",
        "seasonality_note": "Werte in USD. Hellere Felder zeigen höhere Monatsumsätze.",
        "map_proj": "Kartenprojektion",
        "map_flat": "Flach",
        "map_globe": "Globus",
        "rev_by_country": "Umsatz nach Land",
        "rev_by_country_note": "Ziehen zum Verschieben/Drehen; Scrollen zum Zoomen.",
        "top_markets": "Top 10 Märkte",
        "rev_by_rep": "Umsatz nach Betreuer",
        "market_breakdown": "Marktdetails",
        "col_country": "Land",
        "col_revenue": "Umsatz",
        "col_customers": "Kunden",
        "col_orders": "Bestellungen",
        "col_per_cust": "Umsatz / Kunde",
        "cust_by_rfm": "Kunden nach RFM-Segment",
        "rev_by_rfm": "Umsatz nach RFM-Segment",
        "highlight_seg": "Segment hervorheben",
        "days_since": "Tage seit letztem Kauf",
        "days_since_short": "Tage ohne Kauf",
        "rev_usd": "Umsatz (USD)",
        "orders_lower": "Bestellungen",
        "rec_vs_mon": "Recency vs. Umsatz",
        "rec_vs_mon_note": "Größere Blase = mehr Bestellungen. Gepunktete Linien = Mediane.",
        "cum_rev": "Kumulierter Umsatz",
        "pareto_hover": "%{x:.0f}% der Kunden = %{y:.1f}% des Umsatzes",
        "pareto_annot": "{c:.0f}% der Kunden: {r:.0f}% des Umsatzes",
        "pareto_x": "% der Kunden (absteigend)",
        "pareto_y": "% kumulierter Umsatz",
        "pareto_title": "Umsatzkonzentration (Pareto)",
        "pareto_note": "Gestrichelte Linie entspricht Gleichverteilung.",
        "cohort_title": "Quartals-Kohortenbindung",
        "cohort_note": "% der wiederkehrenden Kunden. Nutzt die gesamte Historie (ignoriert Jahresfilter), berücksichtigt Genre und Land.",
        "cohort_hover": "<b>Kohorte %{y}</b>, %{x}<br>%{z:.0f}% gebunden",
        "action_list": "Aktionsliste",
        "segment": "Segment",
        "search_cust": "Kunde suchen",
        "search_cust_ph": "Name oder E-Mail",
        "cust_caption": "{n} Kunde(n). R, F und M reichen von 1 (niedrig) bis 5 (hoch).",
        "col_customer": "Kunde",
        "col_email": "E-Mail",
        "col_recency": "Recency (Tage)",
        "dl_rfm": "Liste herunterladen (CSV)",
        "csv_rfm": "kunden_rfm.csv",
        "cat_note": "Gesamte Historie. Nur der Genre-Filter gilt hier.",
        "cat_tracks": "Titel im Katalog",
        "cat_unsold": "Unverkaufte Titel",
        "cat_sell": "Sell-through",
        "cat_orphans": "Künstler ohne Album",
        "sell_top12": "Sell-through in den Top 12 Genres",
        "sell_top12_note": "Anteil der Titel mit mindestens einem Verkauf.",
        "sold_lower": "verkauft",
        "avg_rev_price": "Ø Umsatz pro Titel nach Preisklasse",
        "unit_price": "Stückpreis",
        "price_label": "Preis",
        "per_track": "pro Titel",
        "tracks_lower": "Titel",
        "audit": "Prüfung",
        "search_track": "Titel, Künstler oder Album suchen",
        "unsold_caption": "{n} unverkaufte(r) Titel.",
        "col_unsold": "Unverkaufter Titel",
        "col_artist": "Künstler",
        "col_album": "Album",
        "col_genre": "Genre",
        "col_price": "Preis",
        "col_orphan": "Künstler ohne Album",
        "dl_unsold": "Unverkaufte Titel laden (CSV)",
        "csv_unsold": "unverkaufte_titel.csv",
        "sim_note": "Hypothetisches Szenario. Die Elastizität ist eine Annahme, nicht aus der Datenbank geschätzt.",
        "price_change": "Preisänderung (%)",
        "price_resp": "Preisreaktion der Kunden",
        "price_resp_help": "-2,0 bedeutet: +10% Preis reduziert die Menge um 20%.",
        "profiles": {
            "Geringe Sensitivität (-0,5)": -0.5,
            "Proportional (-1,0)": -1.0,
            "Hohe Sensitivität (-2,0)": -2.0,
        },
        "default_profile": "Proportional (-1,0)",
        "hist_rev": "Historischer Umsatz",
        "sim_rev": "Simulierter Umsatz",
        "est_vol": "Geschätztes Volumen",
        "scen_sel": "Gewähltes Szenario",
        "scen_no_react": "Keine Nachfragereaktion",
        "curr_rev": "Aktueller Umsatz",
        "sim_title": "Umsatzsensitivität zum Preis",
        "sim_info": "Unter dieser Annahme liegt der höchste Umsatz zwischen -30% und +50% bei {best:+d}% Preisänderung. Vor Einführung testen.",
    },
}

# ---------------------------------------------------------------------------
# Theme
# ---------------------------------------------------------------------------
PRIMARY = "#8b72f0"
SECONDARY = "#149e8e"
GRID = "#232b47"
TEXT = "#b9c0d8"
SURFACE = "#141a2e"
SEQUENTIAL = [[0.0, "#1d2342"], [0.5, "#6650c8"], [1.0, "#c9bcff"]]

CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');
    html, body, .stApp, .stApp p, .stApp label, .stApp button, .stApp input,
    .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
        font-family: 'Plus Jakarta Sans', system-ui, sans-serif;
    }
    .stApp {
        background:
            radial-gradient(900px 500px at 85% -10%, rgba(139,114,240,.16), transparent 60%),
            radial-gradient(700px 450px at 10% 0%, rgba(20,158,142,.10), transparent 60%),
            #0c1020;
    }
    #MainMenu, footer {visibility: hidden;}
    header {background: transparent !important;}
    .block-container {padding-top: 2.4rem; max-width: 1380px;}
    section[data-testid="stSidebar"] {background: #0f1426; border-right: 1px solid #222a46;}

    .hero {
        padding: 28px 32px; border-radius: 22px; margin-bottom: 18px;
        background: linear-gradient(120deg, rgba(139,114,240,.22), rgba(20,158,142,.10) 60%, rgba(20,26,46,.6));
        border: 1px solid rgba(160,145,255,.22);
    }
    .hero .eyebrow {font-size: .72rem; font-weight: 700; letter-spacing: .16em;
        text-transform: uppercase; color: #b4a4ff;}
    .hero .title {font-size: 2rem; font-weight: 800; letter-spacing: -.03em;
        color: #f6f7fc; margin: 6px 0 4px; line-height: 1.2;}
    .hero .text {color: #b9c0d8; margin-bottom: 14px; line-height: 1.6;}
    .chip {display: inline-block; padding: 4px 12px; margin: 0 6px 6px 0; border-radius: 999px;
        font-size: .76rem; font-weight: 600; color: #dcd6ff;
        background: rgba(139,114,240,.14); border: 1px solid rgba(139,114,240,.30);}

    div[data-testid="stMetric"], [class*="st-key-card"] {
        background: linear-gradient(180deg, #171e35, #12182b);
        border-color: #252e4d !important; border-radius: 18px !important;
        box-shadow: 0 10px 30px rgba(3,6,18,.35);
        transition: border-color .2s ease, transform .2s ease;
    }
    div[data-testid="stMetric"]:hover {border-color: #6d5bd0 !important; transform: translateY(-3px);}
    [class*="st-key-card"]:hover {border-color: #3d4875 !important;}
    div[data-testid="stMetricValue"] {font-weight: 800; letter-spacing: -.02em;}

    .stTabs [data-baseweb="tab-list"] {
        gap: 6px; padding: 6px; border-radius: 14px; margin: 14px 0 12px;
        background: #12182b; border: 1px solid #252e4d; width: fit-content; max-width: 100%;
    }
    .stTabs [data-baseweb="tab"] {height: 38px; padding: 0 18px; border-radius: 10px; font-weight: 600;}
    .stTabs [aria-selected="true"] {background: rgba(139,114,240,.24); color: #fff !important;}
    .stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] {display: none;}

    div[data-testid="stDataFrame"] {border-radius: 14px; overflow: hidden;}
    .stButton button, .stDownloadButton button {border-radius: 12px; font-weight: 600;}
    @media (prefers-reduced-motion: reduce) {
        div[data-testid="stMetric"], [class*="st-key-card"] {transition: none;}
        div[data-testid="stMetric"]:hover {transform: none;}
    }
</style>
"""

ISO3 = {
    "USA": "USA", "Canada": "CAN", "France": "FRA", "Brazil": "BRA",
    "Germany": "DEU", "United Kingdom": "GBR", "Czech Republic": "CZE",
    "Portugal": "PRT", "India": "IND", "Chile": "CHL", "Argentina": "ARG",
    "Australia": "AUS", "Austria": "AUT", "Belgium": "BEL", "Denmark": "DNK",
    "Finland": "FIN", "Hungary": "HUN", "Ireland": "IRL", "Italy": "ITA",
    "Netherlands": "NLD", "Norway": "NOR", "Poland": "POL", "Spain": "ESP",
    "Sweden": "SWE",
}

SCHEMAS: tuple[tuple[tuple[str, str], ...], ...] = (
    (
        ("line", "InvoiceLine"), ("invoice", "Invoice"), ("customer", "Customer"),
        ("employee", "Employee"), ("track", "Track"), ("album", "Album"),
        ("artist", "Artist"), ("genre", "Genre"),
    ),
    (
        ("line", "invoice_items"), ("invoice", "invoices"), ("customer", "customers"),
        ("employee", "employees"), ("track", "tracks"), ("album", "albums"),
        ("artist", "artists"), ("genre", "genres"),
    ),
)


# ---------------------------------------------------------------------------
# Data
# ---------------------------------------------------------------------------
def connect_readonly(path: str) -> sqlite3.Connection:
    return sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro", uri=True)


def find_database() -> tuple[str, tuple[tuple[str, str], ...]] | None:
    base = Path(__file__).resolve().parent
    for path in sorted([*base.glob("*.db"), *base.glob("*.sqlite*")]):
        try:
            with closing(connect_readonly(str(path))) as conn:
                tables = {
                    r[0]
                    for r in conn.execute("SELECT name FROM sqlite_master WHERE type='table'")
                }
        except sqlite3.Error:
            continue
        for schema in SCHEMAS:
            if {table for _, table in schema} <= tables:
                return str(path), schema
    return None


@st.cache_data(show_spinner=False)
def load_data(path: str, schema_items: tuple[tuple[str, str], ...], modified_at: float):
    del modified_at
    t = dict(schema_items)
    sales_sql = f"""
        SELECT i.InvoiceId, i.InvoiceDate,
               i.BillingCountry AS Country,
               c.CustomerId, c.FirstName || ' ' || c.LastName AS Customer, c.Email,
               e.FirstName || ' ' || e.LastName AS SupportRep,
               g.Name AS Genre,
               ar.Name AS Artist,
               t.TrackId, il.Quantity, il.UnitPrice * il.Quantity AS Revenue
        FROM {t['line']} il
        JOIN {t['invoice']} i ON i.InvoiceId = il.InvoiceId
        JOIN {t['customer']} c ON c.CustomerId = i.CustomerId
        JOIN {t['track']} t ON t.TrackId = il.TrackId
        LEFT JOIN {t['employee']} e ON e.EmployeeId = c.SupportRepId
        LEFT JOIN {t['album']} al ON al.AlbumId = t.AlbumId
        LEFT JOIN {t['artist']} ar ON ar.ArtistId = al.ArtistId
        LEFT JOIN {t['genre']} g ON g.GenreId = t.GenreId
    """
    catalog_sql = f"""
        SELECT t.TrackId, t.Name AS Track, t.UnitPrice,
               al.Title AS Album,
               ar.Name AS Artist,
               g.Name AS Genre,
               COALESCE(SUM(il.Quantity), 0) AS UnitsSold,
               COALESCE(SUM(il.UnitPrice * il.Quantity), 0) AS TotalRevenue
        FROM {t['track']} t
        LEFT JOIN {t['album']} al ON al.AlbumId = t.AlbumId
        LEFT JOIN {t['artist']} ar ON ar.ArtistId = al.ArtistId
        LEFT JOIN {t['genre']} g ON g.GenreId = t.GenreId
        LEFT JOIN {t['line']} il ON il.TrackId = t.TrackId
        GROUP BY t.TrackId, t.Name, t.UnitPrice, al.Title, ar.Name, g.Name
    """
    orphan_sql = f"""
        SELECT ar.Name AS Artist
        FROM {t['artist']} ar
        LEFT JOIN {t['album']} al ON al.ArtistId = ar.ArtistId
        WHERE al.AlbumId IS NULL
        ORDER BY ar.Name
    """
    with closing(connect_readonly(path)) as conn:
        sales = pd.read_sql_query(sales_sql, conn, parse_dates=["InvoiceDate"])
        catalog = pd.read_sql_query(catalog_sql, conn)
        orphans = pd.read_sql_query(orphan_sql, conn)
    sales["Year"] = sales["InvoiceDate"].dt.year
    return sales, catalog, orphans


def localize_nulls(df: pd.DataFrame, cols: tuple[str, ...], fallback: str) -> pd.DataFrame:
    out = df.copy()
    for col in cols:
        if col in out.columns:
            out[col] = out[col].fillna(fallback)
    return out


# ---------------------------------------------------------------------------
# Metrics
# ---------------------------------------------------------------------------
@st.cache_data(show_spinner=False)
def build_rfm_cached(sales_key: tuple, sales: pd.DataFrame) -> pd.DataFrame:
    del sales_key
    reference = sales["InvoiceDate"].max() + pd.Timedelta(days=1)
    rfm = sales.groupby(["CustomerId", "Customer", "Email"], as_index=False, dropna=False).agg(
        LastPurchase=("InvoiceDate", "max"),
        Frequency=("InvoiceId", "nunique"),
        Monetary=("Revenue", "sum"),
    )
    rfm["Recency"] = (reference - rfm["LastPurchase"]).dt.days

    def score(series: pd.Series, ascending: bool = True) -> pd.Series:
        pct = series.rank(pct=True, ascending=ascending, method="average")
        return np.ceil(pct * 5).clip(1, 5).astype(int)

    rfm["R"] = score(rfm["Recency"], ascending=False)
    rfm["F"] = score(rfm["Frequency"])
    rfm["M"] = score(rfm["Monetary"])
    value = (rfm["F"] + rfm["M"]) / 2
    rfm["SegmentKey"] = np.select(
        [
            (rfm["R"] >= 4) & (value >= 4),
            (rfm["R"] >= 3) & (value >= 3),
            rfm["R"] >= 4,
            (rfm["R"] <= 2) & (value >= 3),
        ],
        ["champions", "loyal", "recent", "at_risk"],
        default="hibernating",
    )
    return rfm


def build_rfm(sales: pd.DataFrame, tr: dict) -> pd.DataFrame:
    key = (
        len(sales),
        float(sales["Revenue"].sum()) if not sales.empty else 0.0,
        str(sales["InvoiceDate"].max()) if not sales.empty else "",
    )
    rfm = build_rfm_cached(key, sales).copy()
    rfm["Segment"] = rfm["SegmentKey"].map(tr["seg_names"])
    return rfm


def build_cohort(sales: pd.DataFrame) -> pd.DataFrame:
    df = sales[["CustomerId", "InvoiceDate"]].copy()
    df["Quarter"] = df["InvoiceDate"].dt.to_period("Q")
    df["Cohort"] = df.groupby("CustomerId")["Quarter"].transform("min")
    df["Offset"] = (df["Quarter"].dt.year - df["Cohort"].dt.year) * 4 + (
        df["Quarter"].dt.quarter - df["Cohort"].dt.quarter
    )
    table = df.groupby(["Cohort", "Offset"])["CustomerId"].nunique().unstack()
    last = df["Quarter"].max()
    for cohort in table.index:
        elapsed = (last.year - cohort.year) * 4 + last.quarter - cohort.quarter
        for offset in table.columns:
            if offset <= elapsed and pd.isna(table.loc[cohort, offset]):
                table.loc[cohort, offset] = 0
    retention = table.div(table[0], axis=0) * 100
    retention.index = retention.index.astype(str)
    return retention


def yoy_delta(history: pd.DataFrame, selected_years: list[int], metric) -> str | None:
    year = max(selected_years)
    current = history[history["Year"] == year]
    if current.empty:
        return None
    last_month = current["InvoiceDate"].dt.month.max()
    previous = history[
        (history["Year"] == year - 1) & (history["InvoiceDate"].dt.month <= last_month)
    ]
    prev_val = metric(previous)
    if previous.empty or prev_val <= 0:
        return None
    return f"{(metric(current) / prev_val - 1) * 100:+.1f}%"


def safe_div(numerator: float, denominator: float) -> float:
    return numerator / denominator if denominator else 0.0


def money(value: float) -> str:
    return f"${value:,.2f}"


def kpi_row(df: pd.DataFrame, history: pd.DataFrame, years: list[int], tr: dict) -> None:
    kpis = (
        (tr["kpi_rev"], lambda d: d["Revenue"].sum(), "money", tr["kpi_rev_help"]),
        (tr["kpi_orders"], lambda d: d["InvoiceId"].nunique(), "int", tr["kpi_orders_help"]),
        (
            tr["kpi_aov"],
            lambda d: safe_div(d["Revenue"].sum(), d["InvoiceId"].nunique()),
            "money",
            tr["kpi_aov_help"],
        ),
        (
            tr["kpi_rpc"],
            lambda d: safe_div(d["Revenue"].sum(), d["CustomerId"].nunique()),
            "money",
            tr["kpi_rpc_help"],
        ),
        (tr["kpi_cust"], lambda d: d["CustomerId"].nunique(), "int", tr["kpi_cust_help"]),
    )
    months = list(df.groupby(df["InvoiceDate"].dt.to_period("M")))
    for column, (label, metric, kind, help_text) in zip(st.columns(len(kpis)), kpis):
        value = metric(df)
        text = money(value) if kind == "money" else f"{int(value):,}"
        column.metric(
            label,
            text,
            yoy_delta(history, years, metric),
            help=help_text,
            border=True,
            chart_data=[float(metric(g)) for _, g in months],
            chart_type="area",
        )
    year = max(years)
    st.caption(tr["kpi_caption"].format(y=year, py=year - 1))


def action_cards(rfm: pd.DataFrame, catalog: pd.DataFrame, tr: dict) -> None:
    risk = rfm[rfm["SegmentKey"] == "at_risk"]
    by_customer = rfm["Monetary"].sort_values(ascending=False)
    top_n = max(1, int(np.ceil(len(by_customer) * 0.2)))
    concentration = safe_div(by_customer.head(top_n).sum(), by_customer.sum()) * 100
    cards = [
        (
            tr["card_conc"],
            f"{concentration:.0f}%",
            tr["card_conc_detail"].format(n=top_n),
            tr["card_conc_action"],
        ),
        (
            tr["card_risk"],
            str(len(risk)),
            tr["card_risk_detail"].format(amount=money(risk["Monetary"].sum()).replace("$", r"\$")),
            tr["seg_actions"]["at_risk"],
        ),
    ]
    if not catalog.empty:
        unsold = int((catalog["UnitsSold"] == 0).sum())
        cards.append(
            (
                tr["card_idle"],
                f"{unsold / len(catalog) * 100:.0f}%",
                tr["card_idle_detail"],
                tr["card_idle_action"],
            )
        )
    for column, (title, number, detail, action) in zip(st.columns(len(cards)), cards):
        slug = "".join(c if c.isalnum() else "-" for c in title.lower())
        with column.container(border=True, key=f"card-action-{slug}", height="stretch"):
            st.caption(title.upper())
            st.markdown(f"### {number}")
            st.markdown(detail)
            st.caption(f"-> {action}")


# ---------------------------------------------------------------------------
# Charts
# ---------------------------------------------------------------------------
def style(fig: go.Figure, height: int = 340) -> go.Figure:
    fig.update_layout(
        template="plotly_dark",
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=36, b=8),
        font=dict(family="Plus Jakarta Sans, sans-serif", size=12, color=TEXT),
        barcornerradius=8,
        bargap=0.32,
        hoverlabel=dict(
            bgcolor="#1d2442",
            bordercolor="#4a3fa0",
            font=dict(color="#f6f7fc", size=13),
        ),
        legend=dict(orientation="h", y=1.14, x=0, bgcolor="rgba(0,0,0,0)"),
    )
    fig.update_xaxes(showgrid=False, zeroline=False, showline=False, ticks="", automargin=True)
    fig.update_yaxes(gridcolor=GRID, griddash="dot", zeroline=False, ticks="", automargin=True)
    return fig


def show(title: str, fig: go.Figure, note: str | None = None, config: dict | None = None) -> None:
    slug = "".join(c if c.isalnum() else "-" for c in title.lower())
    with st.container(border=True, key=f"card-{slug}"):
        st.markdown(f"**{title}**")
        if note:
            st.caption(note)
        st.plotly_chart(
            fig,
            width="stretch",
            theme=None,
            config={"displayModeBar": False, **(config or {})},
        )


def ranking(
    df: pd.DataFrame, column: str, tr: dict, top: int = 10, height: int = 340
) -> go.Figure:
    total = df["Revenue"].sum()
    data = df.groupby(column)["Revenue"].sum().nlargest(top).sort_values()
    share = data / total * 100 if total else data * 0
    fig = go.Figure(
        go.Bar(
            x=data.values,
            y=data.index,
            orientation="h",
            marker=dict(color=data.values, colorscale=[[0, "#4b3f8f"], [1, "#a996ff"]]),
            text=[money(v) for v in data.values],
            textposition="outside",
            cliponaxis=False,
            customdata=share.values,
            hovertemplate=(
                f"<b>%{{y}}</b><br>$%{{x:,.2f}}<br>"
                f"%{{customdata:.1f}}% {tr['of_total']}<extra></extra>"
            ),
        )
    )
    style(fig, height)
    max_val = float(data.max()) if not data.empty else 1.0
    fig.update_xaxes(visible=False, range=[0, max_val * 1.28])
    fig.update_yaxes(showgrid=False)
    return fig


# ---------------------------------------------------------------------------
# Tabs
# ---------------------------------------------------------------------------
def tab_overview(
    df: pd.DataFrame, years: list[int], catalog: pd.DataFrame, rfm: pd.DataFrame, tr: dict
) -> None:
    action_cards(rfm, catalog, tr)

    left, right = st.columns(2)
    grain_keys = list(tr["grains"].keys())
    grain_key = left.segmented_control(
        tr["group_by"],
        grain_keys,
        format_func=lambda k: tr["grains"][k],
        default="month",
        key="grain",
    ) or "month"
    top = right.segmented_control(tr["ranking_items"], [5, 10, 15], default=10, key="top") or 10

    rule = {"month": "MS", "quarter": "QS", "year": "YS"}[grain_key]
    series = df.set_index("InvoiceDate")["Revenue"].resample(rule).sum()
    series = series[series.index.year.isin(years)]
    if grain_key == "month":
        labels = [f"{tr['months'][d.month - 1]}/{d.year}" for d in series.index]
    elif grain_key == "quarter":
        labels = [f"{tr['q_prefix']}{d.quarter}/{d.year}" for d in series.index]
    else:
        labels = [str(d.year) for d in series.index]

    fig = go.Figure()
    fig.add_scatter(
        x=labels,
        y=series.values,
        name=tr["kpi_rev"],
        mode="lines+markers",
        line=dict(color=PRIMARY, width=3, shape="spline", smoothing=0.6),
        marker=dict(size=8, color=SURFACE, line=dict(width=2, color=PRIMARY)),
        fill="tozeroy",
        fillgradient=dict(
            type="vertical",
            colorscale=[[0, "rgba(139,114,240,0)"], [1, "rgba(139,114,240,0.40)"]],
        ),
        hovertemplate="$%{y:,.2f}",
    )
    if grain_key == "month":
        fig.add_scatter(
            x=labels,
            y=series.rolling(3, min_periods=1).mean(),
            name=tr["moving_avg"],
            line=dict(color=SECONDARY, width=2, dash="dot"),
            hovertemplate="$%{y:,.2f}",
        )
    style(fig, 420)
    if not series.empty:
        average = float(series.mean())
        fig.add_hline(
            y=average,
            line=dict(color="#6b7499", width=1, dash="dash"),
            annotation_text=f"{tr['avg']} {money(average)}",
            annotation_position="bottom right",
        )
        peak = int(np.argmax(series.values))
        fig.add_annotation(
            x=labels[peak],
            y=float(series.iloc[peak]),
            text=f"{tr['peak']}: {money(float(series.iloc[peak]))}",
            showarrow=True,
            arrowcolor="#a996ff",
            ax=0,
            ay=-32,
            bgcolor="#1d2442",
            bordercolor="#4a3fa0",
            borderpad=5,
        )
    fig.update_xaxes(
        type="category",
        nticks=10,
        showspikes=True,
        spikemode="across",
        spikethickness=1,
        spikecolor="#6b7499",
        spikedash="dot",
        rangeslider=dict(visible=grain_key == "month", thickness=0.08, bgcolor="#12182b"),
    )
    fig.update_yaxes(rangemode="tozero")
    fig.update_layout(hovermode="x unified")
    show(tr["rev_trend"], fig, tr["rev_trend_note"])

    left, right = st.columns(2)
    with left:
        show(tr["top_genres"].format(n=top), ranking(df, "Genre", tr, top, max(300, top * 32)))
    with right:
        show(tr["top_artists"].format(n=top), ranking(df, "Artist", tr, top, max(300, top * 32)))

    heat = df.assign(Month=df["InvoiceDate"].dt.month).pivot_table(
        index="Year", columns="Month", values="Revenue", aggfunc="sum"
    )
    heat = heat.reindex(columns=range(1, 13))
    cells = [["" if pd.isna(v) else f"{v:.0f}" for v in row] for row in heat.values]
    fig = go.Figure(
        go.Heatmap(
            z=heat.values,
            x=tr["months"],
            y=heat.index.astype(str),
            colorscale=SEQUENTIAL,
            text=cells,
            texttemplate="%{text}",
            showscale=False,
            xgap=5,
            ygap=5,
            hoverongaps=False,
            hovertemplate="<b>%{x} %{y}</b><br>$%{z:,.2f}<extra></extra>",
        )
    )
    style(fig, max(260, 52 * len(heat.index) + 60))
    fig.update_yaxes(autorange="reversed", type="category", showgrid=False)
    fig.update_xaxes(side="top")
    show(tr["seasonality"], fig, tr["seasonality_note"])


def tab_markets(df: pd.DataFrame, tr: dict) -> None:
    geo = df.groupby("Country", as_index=False).agg(
        Revenue=("Revenue", "sum"),
        Customers=("CustomerId", "nunique"),
        Orders=("InvoiceId", "nunique"),
    )
    geo["PerCustomer"] = geo["Revenue"] / geo["Customers"].replace(0, np.nan)
    geo["ISO"] = geo["Country"].map(ISO3)

    view = st.segmented_control(
        tr["map_proj"],
        ["flat", "globe"],
        format_func=lambda k: tr["map_flat"] if k == "flat" else tr["map_globe"],
        default="flat",
        key="map_view",
    ) or "flat"
    fig = px.choropleth(
        geo.dropna(subset=["ISO"]),
        locations="ISO",
        color="Revenue",
        hover_name="Country",
        color_continuous_scale=SEQUENTIAL,
        hover_data={"ISO": False, "Revenue": ":,.2f", "Customers": True},
        labels={"Revenue": tr["rev_usd"], "Customers": tr["col_customers"]},
    )
    fig.update_traces(marker_line_color="#0c1020", marker_line_width=0.8)
    fig.update_geos(
        projection_type="orthographic" if view == "globe" else "natural earth",
        bgcolor="rgba(0,0,0,0)",
        showframe=False,
        showland=True,
        landcolor="#1c2340",
        showocean=view == "globe",
        oceancolor="#101630",
        showcountries=True,
        countrycolor="#343e66",
        showcoastlines=False,
    )
    style(fig, 480)
    fig.update_layout(
        coloraxis_colorbar=dict(thickness=10, len=0.6, title="USD"),
        margin=dict(l=0, r=0, t=8, b=0),
    )
    show(tr["rev_by_country"], fig, tr["rev_by_country_note"], config={"scrollZoom": True})

    left, right = st.columns(2)
    with left:
        show(tr["top_markets"], ranking(df, "Country", tr))
    with right:
        show(tr["rev_by_rep"], ranking(df, "SupportRep", tr))

    st.markdown(f"**{tr['market_breakdown']}**")
    st.dataframe(
        geo.drop(columns="ISO").sort_values("Revenue", ascending=False),
        hide_index=True,
        width="stretch",
        column_config={
            "Country": tr["col_country"],
            "Revenue": st.column_config.NumberColumn(tr["col_revenue"], format="$%.2f"),
            "Customers": tr["col_customers"],
            "Orders": tr["col_orders"],
            "PerCustomer": st.column_config.NumberColumn(tr["col_per_cust"], format="$%.2f"),
        },
    )


def tab_customers(df: pd.DataFrame, history: pd.DataFrame, rfm: pd.DataFrame, tr: dict) -> None:
    segments = rfm.groupby("Segment").agg(
        Customers=("CustomerId", "count"),
        Revenue=("Monetary", "sum"),
    )

    left, right = st.columns(2)
    for column, field, title in (
        (left, "Customers", tr["cust_by_rfm"]),
        (right, "Revenue", tr["rev_by_rfm"]),
    ):
        data = segments[field].sort_values()
        total = data.sum()
        share = data / total * 100 if total else data * 0
        labels = [money(v) if field == "Revenue" else f"{v:.0f}" for v in data.values]
        fig = go.Figure(
            go.Bar(
                x=data.values,
                y=data.index,
                orientation="h",
                marker_color=PRIMARY if field == "Customers" else SECONDARY,
                text=[f"{t}  ·  {p:.0f}%" for t, p in zip(labels, share.values)],
                textposition="outside",
                cliponaxis=False,
                hovertemplate="<b>%{y}</b><br>%{text}<extra></extra>",
            )
        )
        style(fig, 300)
        max_val = float(data.max()) if not data.empty else 1.0
        fig.update_xaxes(visible=False, range=[0, max_val * 1.5])
        fig.update_yaxes(showgrid=False)
        with column:
            show(title, fig)

    present_keys = [k for k in tr["seg_names"] if k in set(rfm["SegmentKey"])]
    left, right = st.columns(2)
    with left:
        highlight_key = st.segmented_control(
            tr["highlight_seg"],
            present_keys,
            format_func=lambda k: tr["seg_names"][k],
            key="highlight",
        )
        chosen = rfm["SegmentKey"] == highlight_key if highlight_key else rfm["SegmentKey"].notna()
        freq_max = max(float(rfm["Frequency"].max()), 1.0)
        fig = go.Figure()
        for part, color, opacity in (
            (rfm[~chosen], "#4a5378", 0.35),
            (rfm[chosen], PRIMARY, 0.85),
        ):
            fig.add_scatter(
                x=part["Recency"],
                y=part["Monetary"],
                mode="markers",
                showlegend=False,
                marker=dict(
                    size=8 + 14 * part["Frequency"] / freq_max,
                    color=color,
                    opacity=opacity,
                    line=dict(width=2, color=SURFACE),
                ),
                customdata=part[["Customer", "Segment", "Frequency"]].values,
                hovertemplate=(
                    "<b>%{customdata[0]}</b><br>%{customdata[1]}<br>"
                    f"%{{x}} {tr['days_since_short']}<br>$%{{y:,.2f}}<br>"
                    f"%{{customdata[2]}} {tr['orders_lower']}<extra></extra>"
                ),
            )
        style(fig, 360)
        median = dict(color="#59628a", width=1, dash="dot")
        fig.add_vline(x=float(rfm["Recency"].median()), line=median)
        fig.add_hline(y=float(rfm["Monetary"].median()), line=median)
        fig.update_xaxes(title=tr["days_since"])
        fig.update_yaxes(title=tr["rev_usd"])
        show(tr["rec_vs_mon"], fig, tr["rec_vs_mon_note"])
    with right:
        ordered = rfm["Monetary"].sort_values(ascending=False)
        share_customers = np.arange(1, len(ordered) + 1) / len(ordered) * 100
        total_rev = ordered.sum()
        share_revenue = (ordered.cumsum() / total_rev * 100).to_numpy() if total_rev else np.zeros_like(share_customers)
        fig = go.Figure()
        fig.add_scatter(
            x=share_customers,
            y=share_revenue,
            name=tr["cum_rev"],
            line=dict(color=PRIMARY, width=3),
            fill="tozeroy",
            fillcolor="rgba(139,114,240,0.18)",
            showlegend=False,
            hovertemplate=f"{tr['pareto_hover']}<extra></extra>",
        )
        fig.add_scatter(
            x=[0, 100],
            y=[0, 100],
            mode="lines",
            showlegend=False,
            line=dict(color="#59628a", width=1, dash="dash"),
            hoverinfo="skip",
        )
        mark = min(int(np.searchsorted(share_customers, 20)), len(ordered) - 1)
        style(fig, 360)
        fig.add_annotation(
            x=float(share_customers[mark]),
            y=float(share_revenue[mark]),
            text=tr["pareto_annot"].format(c=share_customers[mark], r=share_revenue[mark]),
            showarrow=True,
            arrowcolor="#a996ff",
            ax=70,
            ay=-36,
            bgcolor="#1d2442",
            bordercolor="#4a3fa0",
            borderpad=5,
        )
        fig.update_xaxes(title=tr["pareto_x"], range=[0, 101])
        fig.update_yaxes(title=tr["pareto_y"], range=[0, 110])
        show(tr["pareto_title"], fig, tr["pareto_note"])

    retention = build_cohort(history)
    cells = [["" if pd.isna(v) else f"{v:.0f}" for v in row] for row in retention.values]
    fig = go.Figure(
        go.Heatmap(
            z=retention.values,
            x=[f"{tr['q_prefix']}+{c}" for c in retention.columns],
            y=retention.index,
            colorscale=SEQUENTIAL,
            zmin=0,
            zmax=100,
            xgap=3,
            ygap=3,
            showscale=False,
            text=cells,
            texttemplate="%{text}",
            textfont=dict(size=10),
            hoverongaps=False,
            hovertemplate=f"{tr['cohort_hover']}<extra></extra>",
        )
    )
    style(fig, max(300, 30 * len(retention.index) + 90))
    fig.update_yaxes(autorange="reversed", type="category", showgrid=False)
    fig.update_xaxes(side="top")
    show(tr["cohort_title"], fig, tr["cohort_note"])

    st.markdown(f"#### {tr['action_list']}")
    left, right = st.columns([3, 2])
    seg_key = left.segmented_control(
        tr["segment"],
        present_keys,
        format_func=lambda k: tr["seg_names"][k],
        key="segment",
    )
    search = right.text_input(tr["search_cust"], placeholder=tr["search_cust_ph"], key="who")
    if seg_key:
        st.info(tr["seg_actions"][seg_key])

    table = rfm.sort_values("Monetary", ascending=False)
    if seg_key:
        table = table[table["SegmentKey"] == seg_key]
    if search:
        found = (
            table["Customer"].str.contains(search, case=False, regex=False, na=False)
            | table["Email"].str.contains(search, case=False, regex=False, na=False)
        )
        table = table[found]
    table = table[["Customer", "Email", "Segment", "Recency", "Frequency", "Monetary", "R", "F", "M"]]
    st.caption(tr["cust_caption"].format(n=len(table)))
    max_monetary = max(float(rfm["Monetary"].max()), 1.0)
    st.dataframe(
        table,
        hide_index=True,
        width="stretch",
        column_config={
            "Customer": tr["col_customer"],
            "Email": tr["col_email"],
            "Segment": tr["segment"],
            "Recency": tr["col_recency"],
            "Frequency": tr["col_orders"],
            "Monetary": st.column_config.ProgressColumn(
                tr["col_revenue"], format="$%.2f", min_value=0, max_value=max_monetary
            ),
        },
    )
    st.download_button(
        tr["dl_rfm"],
        table.to_csv(index=False).encode("utf-8-sig"),
        tr["csv_rfm"],
        "text/csv",
    )


def tab_catalog(catalog: pd.DataFrame, orphans: pd.DataFrame, tr: dict) -> None:
    st.caption(tr["cat_note"])
    unsold = catalog[catalog["UnitsSold"] == 0]
    sell_through = (1 - len(unsold) / len(catalog)) * 100 if len(catalog) else 0.0
    k1, k2, k3, k4 = st.columns(4)
    k1.metric(tr["cat_tracks"], f"{len(catalog):,}")
    k2.metric(tr["cat_unsold"], f"{len(unsold):,}")
    k3.metric(tr["cat_sell"], f"{sell_through:.1f}%")
    k4.metric(tr["cat_orphans"], len(orphans))

    by_genre = catalog.assign(Sold=catalog["UnitsSold"] > 0).groupby("Genre").agg(
        Tracks=("TrackId", "count"),
        SellThrough=("Sold", "mean"),
        Revenue=("TotalRevenue", "sum"),
    )
    by_price = catalog.groupby("UnitPrice").agg(
        Tracks=("TrackId", "count"),
        Revenue=("TotalRevenue", "sum"),
    )
    by_price["PerTrack"] = by_price["Revenue"] / by_price["Tracks"].replace(0, np.nan)

    left, right = st.columns(2)
    with left:
        data = (by_genre.nlargest(12, "Tracks")["SellThrough"] * 100).sort_values()
        fig = go.Figure()
        fig.add_bar(
            x=[100] * len(data),
            y=data.index,
            orientation="h",
            marker_color="#222a48",
            hoverinfo="skip",
        )
        fig.add_bar(
            x=data.values,
            y=data.index,
            orientation="h",
            marker_color=PRIMARY,
            hovertemplate=f"<b>%{{y}}</b><br>%{{x:.1f}}% {tr['sold_lower']}<extra></extra>",
        )
        for name, value in data.items():
            fig.add_annotation(
                x=102, y=name, text=f"{value:.0f}%", showarrow=False, xanchor="left"
            )
        style(fig, 420)
        fig.update_layout(barmode="overlay", showlegend=False)
        fig.update_xaxes(visible=False, range=[0, 116])
        fig.update_yaxes(showgrid=False)
        show(tr["sell_top12"], fig, tr["sell_top12_note"])
    with right:
        per_track = by_price["PerTrack"].fillna(0)
        fig = go.Figure(
            go.Bar(
                x=[money(p) for p in by_price.index],
                y=per_track,
                width=0.5,
                marker_color=SECONDARY,
                text=[money(v) for v in per_track],
                textposition="outside",
                cliponaxis=False,
                customdata=by_price["Tracks"].values,
                hovertemplate=(
                    f"<b>{tr['price_label']} %{{x}}</b><br>%{{text}} {tr['per_track']}<br>"
                    f"%{{customdata}} {tr['tracks_lower']}<extra></extra>"
                ),
            )
        )
        style(fig, 420)
        fig.update_xaxes(title=tr["unit_price"], type="category")
        max_per = max(float(per_track.max()), 1.0) if not per_track.empty else 1.0
        fig.update_yaxes(visible=False, range=[0, max_per * 1.2])
        show(tr["avg_rev_price"], fig)

    st.markdown(f"**{tr['audit']}**")
    left, right = st.columns([3, 1])
    with left:
        columns = ["Track", "Artist", "Album", "Genre", "UnitPrice"]
        search = st.text_input(tr["search_track"], key="track_search")
        if search:
            match = unsold[["Track", "Artist", "Album"]].apply(
                lambda c: c.str.contains(search, case=False, regex=False, na=False)
            )
            unsold = unsold[match.any(axis=1)]
        st.caption(tr["unsold_caption"].format(n=len(unsold)))
        st.dataframe(
            unsold[columns],
            hide_index=True,
            width="stretch",
            column_config={
                "Track": tr["col_unsold"],
                "Artist": tr["col_artist"],
                "Album": tr["col_album"],
                "Genre": tr["col_genre"],
                "UnitPrice": st.column_config.NumberColumn(tr["col_price"], format="$%.2f"),
            },
        )
        st.download_button(
            tr["dl_unsold"],
            unsold[columns].to_csv(index=False).encode("utf-8-sig"),
            tr["csv_unsold"],
            "text/csv",
        )
    with right:
        st.dataframe(
            orphans,
            hide_index=True,
            width="stretch",
            column_config={"Artist": tr["col_orphan"]},
        )


def tab_simulator(df: pd.DataFrame, tr: dict, lang: str) -> None:
    st.caption(tr["sim_note"])
    left, right = st.columns(2)
    change = left.slider(tr["price_change"], -30, 50, 10, 5)
    profiles = tr["profiles"]
    profile = right.segmented_control(
        tr["price_resp"],
        list(profiles),
        default=tr["default_profile"],
        help=tr["price_resp_help"],
        key=f"profile_{lang}",
    )
    elasticity = profiles.get(profile, -1.0)

    base = float(df["Revenue"].sum())

    def simulate(pct, e):
        return base * (1 + pct / 100) * np.maximum(0, 1 + e * pct / 100)

    result = float(simulate(change, elasticity))
    delta_pct = ((result / base) - 1) * 100 if base else 0.0
    k1, k2, k3 = st.columns(3)
    k1.metric(tr["hist_rev"], money(base))
    k2.metric(tr["sim_rev"], money(result), f"{delta_pct:+.1f}%")
    k3.metric(tr["est_vol"], f"{max(-100, elasticity * change):+.1f}%")

    steps = np.arange(-30, 51, 1)
    sim_curve = simulate(steps, elasticity)
    fig = go.Figure()
    fig.add_scatter(
        x=steps,
        y=sim_curve,
        name=tr["scen_sel"],
        line=dict(color=PRIMARY, width=3),
        hovertemplate="$%{y:,.2f}",
    )
    fig.add_scatter(
        x=steps,
        y=simulate(steps, 0),
        name=tr["scen_no_react"],
        line=dict(color=SECONDARY, width=2, dash="dash"),
        hovertemplate="$%{y:,.2f}",
    )
    fig.add_scatter(
        x=[change],
        y=[result],
        mode="markers",
        showlegend=False,
        hoverinfo="skip",
        marker=dict(size=14, color=PRIMARY, line=dict(width=3, color="white")),
    )
    style(fig, 400)
    fig.add_hline(
        y=base,
        line=dict(color="#59628a", width=1, dash="dot"),
        annotation_text=tr["curr_rev"],
        annotation_position="bottom right",
    )
    fig.add_annotation(
        x=change,
        y=result,
        text=f"{change:+d}%: {money(result)}",
        showarrow=True,
        arrowcolor="#a996ff",
        ax=0,
        ay=-38,
        bgcolor="#1d2442",
        bordercolor="#4a3fa0",
        borderpad=5,
    )
    fig.update_xaxes(title=tr["price_change"], ticksuffix="%")
    fig.update_yaxes(title=tr["rev_usd"])
    fig.update_layout(hovermode="x unified")
    show(tr["sim_title"], fig)
    best = int(steps[np.argmax(sim_curve)])
    st.info(tr["sim_info"].format(best=best))


# ---------------------------------------------------------------------------
# App
# ---------------------------------------------------------------------------
def main() -> None:
    st.markdown(CSS, unsafe_allow_html=True)

    with st.sidebar:
        selected_label = st.selectbox(
            "🌐 Language / Idioma / Lingua / Sprache",
            list(LANG_OPTIONS.keys()),
            index=0,
            key="ui_lang",
        )
    lang = LANG_OPTIONS[selected_label]
    tr = I18N[lang]

    database = find_database()
    if database is None:
        st.error(tr["db_not_found"])
        st.stop()
    path, schema_items = database
    with st.spinner(tr["loading"]):
        sales, catalog, orphans = load_data(path, schema_items, Path(path).stat().st_mtime)
    sales = localize_nulls(sales, ("Country", "SupportRep", "Genre", "Artist"), tr["not_specified"])
    catalog = localize_nulls(catalog, ("Album", "Artist", "Genre"), tr["not_specified"])
    if sales.empty:
        st.warning(tr["no_sales"])
        st.stop()

    all_years = [int(y) for y in sorted(sales["Year"].unique())]
    defaults = {"years": all_years, "genres": [], "countries": []}
    for key, value in defaults.items():
        st.session_state.setdefault(key, value)

    def reset_filters() -> None:
        for key, value in defaults.items():
            st.session_state[key] = value
        for extra_key in ("highlight", "segment", "who", "track_search"):
            st.session_state.pop(extra_key, None)

    with st.sidebar:
        st.markdown("### ◈ CHINOOK INTELLIGENCE")
        st.caption(tr["sidebar_sub"])
        st.divider()
        years = st.pills(tr["year"], all_years, selection_mode="multi", key="years") or all_years
        genres = st.multiselect(
            tr["genre"], sorted(sales["Genre"].unique()), placeholder=tr["all"], key="genres"
        )
        countries = st.multiselect(
            tr["country"], sorted(sales["Country"].unique()), placeholder=tr["all"], key="countries"
        )
        st.button(tr["reset_filters"], on_click=reset_filters, width="stretch")
        st.divider()
        st.caption(
            f"{tr['source']}: {Path(path).name}  \n"
            f"{tr['data_through']} {sales['InvoiceDate'].max().strftime(tr['date_fmt'])}"
        )

    history = sales
    if genres:
        history = history[history["Genre"].isin(genres)]
        catalog = catalog[catalog["Genre"].isin(genres)]
    if countries:
        history = history[history["Country"].isin(countries)]
    df = history[history["Year"].isin(years)]
    if df.empty:
        st.warning(tr["no_data_filter"])
        st.button(tr["reset_filters"], on_click=reset_filters, key="reset_empty")
        st.stop()

    period = (
        tr["all_periods"]
        if len(years) == len(all_years)
        else ", ".join(map(str, sorted(years)))
    )
    total = df["Revenue"].sum()
    genre_revenue = df.groupby("Genre")["Revenue"].sum()
    country_revenue = df.groupby("Country")["Revenue"].sum()
    chips = "".join(
        f'<span class="chip">{escape(text)}</span>'
        for text in (
            period,
            ", ".join(genres) or tr["all_genres"],
            ", ".join(countries) or tr["all_countries"],
        )
    )
    hero_body = tr["hero_text"].format(
        genre=escape(genre_revenue.idxmax()),
        share=genre_revenue.max() / total * 100,
        country=escape(country_revenue.idxmax()),
        amount=money(country_revenue.max()).replace("$", "$"),
    )
    st.markdown(
        f"""
<div class="hero">
<div class="eyebrow">Chinook Intelligence</div>
<div class="title">{escape(tr["hero_title"])}</div>
<div class="text">{hero_body}</div>
{chips}
</div>
""",
        unsafe_allow_html=True,
    )

    rfm = build_rfm(df, tr)
    kpi_row(df, history, years, tr)

    tabs = st.tabs(tr["tabs"])
    with tabs[0]:
        tab_overview(df, years, catalog, rfm, tr)
    with tabs[1]:
        tab_markets(df, tr)
    with tabs[2]:
        tab_customers(df, history, rfm, tr)
    with tabs[3]:
        if catalog.empty:
            st.info(tr["no_tracks_filter"])
        else:
            tab_catalog(catalog, orphans, tr)
    with tabs[4]:
        tab_simulator(df, tr, lang)


main()
