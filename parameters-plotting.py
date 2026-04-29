import pandas as pd
import pandas as pd
import matplotlib.pyplot as plt
import numpy as np

file_soft = "/cdata1/senaozgur/nicer/MAXIJ1820p070/nicer_automatic/commonFiles/results/model_tables/model_soft_95.txt"
file_hims_decay="/cdata1/senaozgur/nicer/MAXIJ1820p070/nicer_automatic/commonFiles/results/model_tables/model_hims_decay_101.txt"
df_hard = pd.read_csv( "/cdata1/senaozgur/nicer/MAXIJ1820p070/nicer_automatic/commonFiles/results/model_tables/model_hard_98.txt", sep=r"\s+")
df_hard["state"] = "hard"
df_hims=pd.read_csv( "/cdata1/senaozgur/nicer/MAXIJ1820p070/nicer_automatic/commonFiles/results/model_tables/model_hims_99.txt",sep=r"\s+")
df_hims["state"] = "hims"


df_hard_decay=pd.read_csv( "/cdata1/senaozgur/nicer/MAXIJ1820p070/nicer_automatic/commonFiles/results/model_tables/model_hard_decay_104.txt",sep=r"\s+")
df_hard_decay["state"] = "hard_decay"

df_soft = pd.read_csv(file_soft,sep=r"\s+")
df_hims_decay = pd.read_csv(file_hims_decay,sep=r"\s+")
df_soft["state"] = "soft"
df_hims_decay["state"] = "hims_decay"

df_all = pd.concat([df_hard, df_hims,df_hims_decay, df_soft], ignore_index=True)
states = df_all["state"].unique()
state_colors = {'hard': 'red', 'hims': 'blue', 'soft': 'green', 'hims_decay': 'purple'}
state_markers = {'hard': 'o', 'hims': 's', 'soft': '^', 'hims_decay': 'D'}

parameters = [
    
    {"name": "Edge_Energy_(keV)", "label": "Edge Energy", "unit": "keV"},
    {"name": "nthComp.Gamma", "label": "nthComp Γ", "unit": ""},
    {"name": "nthComp.norm:", "label": "nthComp Norm", "unit": ""},
    {"name": "Tin_(keV)", "label": "Tin", "unit": "keV"},
    {"name": "Normalization_(diskbb)", "label": "Diskbb Norm", "unit": ""}
]

# Durum renkleri ve işaretçileri
states = df_all["state"].unique()
state_colors = {'hard': '#E41A1C', 'hims': '#377EB8', 'soft': '#4DAF4A', 'hims_decay': '#984EA3'}
state_markers = {'hard': 'o', 'hims': 's', 'soft': '^', 'hims_decay': 'D'}
state_labels = {'hard': 'Hard', 'hims': 'HIMS', 'soft': 'Soft', 'hims_decay': 'HIMS Decay'}


MJD_TRANSITION = 58307
n_panels = len(parameters) + 2  # +1 QPO (en üst) +1 radio (en alt)
fig, axes = plt.subplots(n_panels, 1, figsize=(14, n_panels * 3.5), sharex=True)


# --- QPO Paneli (en üst, axes[0]) ---
qpo_file = "/cdata1/senaozgur/nicer/MAXIJ1820p070/timing_results/commonfiles/MAXIJ1820_qpo_all.csv"
df_qpo = pd.read_csv(qpo_file)
df_qpo["mjd_mid"] = pd.to_numeric(df_qpo["mjd_mid"], errors="coerce")
df_qpo["broad_rms_0p1_30_full"] = pd.to_numeric(df_qpo["broad_rms_0p1_30_full"]*100, errors="coerce")
df_qpo = df_qpo.dropna(subset=["mjd_mid", "broad_rms_0p1_30_full"])
df_qpo["broad_rms_err_full"] = pd.to_numeric(df_qpo["broad_rms_err_full"], errors="coerce") * 100

ax_qpo = axes[0]
ax_qpo.errorbar(
    df_qpo["mjd_mid"],
    df_qpo["broad_rms_0p1_30_full"],
    yerr=df_qpo["broad_rms_err_full"],
    fmt="o",
    color="black",
    capsize=2,
    markersize=4,
    linewidth=0.8,
    elinewidth=0.8,
    alpha=0.8,
    markeredgecolor="black",
    markeredgewidth=0.5
)

ax_qpo.set_ylabel("RMS amp. (%)")
for idx, param in enumerate(parameters):
    ax = axes[idx + 1]  # idx=0 QPO paneli için ayrıldı
    param_name = param["name"]

    if param_name in df_all.columns:

        for state in states:
            d = df_all[df_all["state"] == state].copy()

            if param_name in d.columns and not d.empty:
                
                
                    err_low_col = param_name + '_errlow' if param_name + '_errlow' in d.columns else None
                    err_high_col = param_name + '_errhigh' if param_name + '_errhigh' in d.columns else None

                    if err_low_col and err_high_col and param_name in d.columns:
                        try:
                            yerr_low = abs(d[param_name] - d[err_low_col])
                            yerr_high = abs(d[err_high_col] - d[param_name])

                            with np.errstate(divide='ignore', invalid='ignore'):
                                error_ratio = np.where(
                                    d[param_name] != 0,
                                    (yerr_low + yerr_high) / (2 * np.abs(d[param_name])),
                                    np.nan
                                )

                            valid_mask = ~np.isnan(error_ratio)
                            if valid_mask.any():
                                if param_name == 'nthComp.kT_e:':
                                    error_threshold = 5.0
                                else:
                                    error_threshold = 2.0

                                mask = valid_mask & (error_ratio < error_threshold)

                                if mask.any():
                                    ax.errorbar(
                                        d.loc[mask, "MJD"],
                                        d.loc[mask, param_name],
                                        yerr=[yerr_low[mask], yerr_high[mask]],
                                        fmt=state_markers[state],
                                        color=state_colors[state],
                                        capsize=2,
                                        label=state_labels[state] if idx == 0 else "",
                                        alpha=0.7,
                                        markersize=5,
                                        linewidth=0.8,
                                        elinewidth=0.8
                                    )
                        except:
                            ax.scatter(
                                d["MJD"],
                                d[param_name],
                                marker=state_markers[state],
                                color=state_colors[state],
                                s=40,
                                alpha=0.7,
                                label=state_labels[state] if idx == 0 else "",
                                edgecolors='black',
                                linewidth=0.5
                            )
                    else:
                        ax.scatter(
                            d["MJD"],
                            d[param_name],
                            marker=state_markers[state],
                            color=state_colors[state],
                            s=50,
                            alpha=0.7,
                            label=state_labels[state] if idx == 0 else "",
                            edgecolors='black',
                            linewidth=0.5
                        )

    ylabel = f"{param['label']}"
    if param["unit"]:
        ylabel += f"\n({param['unit']})"
    ax.set_ylabel(ylabel, fontsize=10)
    ax.grid(True, alpha=0.2, linestyle='--')

    if idx == 0:
        ax.legend(fontsize=9, loc='upper right', ncol=2)  # ilk spectral param paneli

# Radio Flux Density — son panel
ax_radio = axes[len(parameters) + 1]

# Amila verisi
radio_file_amila = "/cdata1/senaozgur/nicer/MAXIJ1820p070/radio_data/amila_radioflux.txt"
df_amila = pd.read_csv(
    radio_file_amila,
    sep=",",
    names=["date_utc", "mjd", "flux_density", "flux_density_err"],
    skiprows=1
)
df_amila["mjd"] = pd.to_numeric(df_amila["mjd"], errors="coerce")
df_amila["flux_density"] = pd.to_numeric(df_amila["flux_density"], errors="coerce")
df_amila["flux_density_err"] = pd.to_numeric(df_amila["flux_density_err"], errors="coerce")
df_amila = df_amila.dropna()

ax_radio.errorbar(
    df_amila["mjd"],
    df_amila["flux_density"],
    yerr=df_amila["flux_density_err"],
    fmt='o',
    color='darkorange',
    capsize=2,
    markersize=5,
    linewidth=0.8,
    elinewidth=0.8,
    alpha=0.8,
    markeredgecolor='black',
    markeredgewidth=0.5,
    label='Amila'
)





ax_radio.set_ylabel("Radio Flux Density\n(Jy)", fontsize=10)
ax_radio.grid(True, alpha=0.2, linestyle='--')
ax_radio.legend(fontsize=9, loc='upper right')

axes[-1].set_xlabel("MJD", fontsize=11)

for ax in axes:
    ax.set_xlim(left=58280, right=58320)


plt.tight_layout()

plt.savefig(
    "spectral_parameters_all_states.png",
    dpi=300,
    bbox_inches="tight"
)

plt.show()
