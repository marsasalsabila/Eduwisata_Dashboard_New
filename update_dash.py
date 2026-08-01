lines = open('dashboard.py', 'r', encoding='utf-8').readlines()
new_lines = lines[:33] # Up to 'if df_all is None...'
new_lines.append('\ntab_analisis, tab_dataset = st.tabs(["📊 Analisis & Visualisasi", "📁 Dataset Ulasan (Step 4)"])\n\n')
new_lines.append('with tab_analisis:\n')

for line in lines[33:]:
    if line.strip() == '':
        new_lines.append('\n')
    else:
        new_lines.append('    ' + line)

new_lines.append('\nwith tab_dataset:\n')
new_lines.append('    st.header("Dataset Ulasan Pengunjung")\n')
new_lines.append('    st.markdown("Ini adalah data mentah hasil ekstraksi topik (Tahap 4) yang digunakan sebagai dasar visualisasi di halaman analisis.")\n')
new_lines.append('    st.dataframe(df_reviews, use_container_width=True)\n')

open('dashboard.py', 'w', encoding='utf-8').writelines(new_lines)
