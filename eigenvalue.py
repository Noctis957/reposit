import numpy as np
import pandas as pd
import serpentTools
from scipy.linalg import eig

# 1. Path to your Serpent results file
res_file = r'C:\Users\KINGS_PC\OneDrive\Desktop\Results\20G_Condense\MMSR_main_full_core_ADI_EnergyCondensationWIMS172_pop_300000.inp_res.m'

#res_file = 'MMSR_sector_core_24g.inp_res.m'
data = serpentTools.read(res_file)

# 2. Auto-detect every universe present in the result file
# res.universes is keyed by (universe_name, burnup, step) tuples
try:
    uni_names = sorted(set(key[0] for key in data.universes.keys()))
except Exception as e:
    print(f"?? Could not auto-detect universes ({e}); falling back to Universe '0'.")
    uni_names = ['0']

print(f"?? Universes detected: {uni_names}\n")

results = []  # collect per-universe summary rows for a final comparison table

for uni_name in uni_names:
    print(f"========================================")
    print(f"  PYTHON ANALYTICAL SOLVER ? Universe: {uni_name}")
    print(f"========================================")

    try:
        # 3. Extract values for this universe
        # Slicing [:] pulls the mean value column and discards the statistical error column
        uni = data.getUniv(uni_name, index=0)
        tot = uni.get('infTot')[:]
        nsf = uni.get('infNsf')[:]
        chi = uni.get('infChit')[:]
        s0_raw = uni.get('infSp0')[:]
        G = len(tot)

        # 4. Shape the scattering matrix into G x G
        # Serpent structures infS0 such that index [g_from, g_to] matches standard ordering
        S = s0_raw.reshape((G, G))

        # 5. Construct the M (Loss & Net Removal) Matrix
        M = np.zeros((G, G))
        for g in range(G):
            for g_prime in range(G):
                if g == g_prime:
                    # Diagonal: Total cross section minus self-scattering
                    M[g, g] = tot[g] - S[g, g]
                else:
                    # Off-diagonal: Negative of scattering from g_prime to g
                    M[g, g_prime] = -S[g_prime, g]

        # 6. Construct the F (Fission Production) Matrix
        F = np.zeros((G, G))
        for g in range(G):
            for g_prime in range(G):
                F[g, g_prime] = chi[g] * nsf[g_prime]

        # 7. Solve the Generalized Eigenvalue Problem: M * phi = (1/k) * F * phi
        # components return eigenvalues (lambda) where k = 1 / lambda
        eigenvalues, eigenvectors = eig(M, F)

        # Filter out complex artifacts, find the real fundamental mode
        real_modes = eigenvalues[np.isreal(eigenvalues)].real
        k_analytical_modes = 1.0 / real_modes
        k_inf_calculated = np.max(k_analytical_modes)

        # Extract Serpent's internal MC calculated k-inf for comparison
        k_inf_serpent = uni.infExp['infKinf']
        bias_pcm = abs(k_inf_calculated - k_inf_serpent) * 1e5

        # 8. Print Output
        print(f"Groups (G):                {G}")
        print(f"Serpent Simulated k-inf:   {k_inf_serpent:.5f}")
        print(f"Analytically Solved k-inf: {k_inf_calculated:.5f}")
        print(f"Absolute Bias (pcm):       {bias_pcm:.1f}\n")

        results.append({
            'Universe': uni_name,
            'Groups': G,
            'k_inf (Serpent)': k_inf_serpent,
            'k_inf (Analytical)': k_inf_calculated,
            'Bias (pcm)': bias_pcm
        })

    except Exception as e:
        print(f"?? Skipping universe {uni_name}. Reason: {e}\n")
        results.append({
            'Universe': uni_name,
            'Groups': np.nan,
            'k_inf (Serpent)': np.nan,
            'k_inf (Analytical)': np.nan,
            'Bias (pcm)': np.nan
        })

# 9. Final summary table across all universes
summary_df = pd.DataFrame(results)
print(f"========================================")
print(f"  SUMMARY ? ALL UNIVERSES")
print(f"========================================")
print(summary_df.to_string(index=False))

# Optional: save the summary table to CSV alongside the results file
summary_csv_path = res_file.rsplit('.', 1)[0] + '_k_inf_summary.csv'
summary_df.to_csv(summary_csv_path, index=False)
print(f"\n?? Summary saved to: {summary_csv_path}")