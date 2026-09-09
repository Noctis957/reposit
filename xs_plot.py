# Muhammad Wazif Bin Mohd Sallehhudin
# XS Plot Codes, 09th September 2026
# Modified: loop over ALL universes in the result file and overlay them
#           together on one plot per cross-section category.
#           Scattering matrix (Task II) stays per-universe (heatmaps can't overlay).
# Ensure plots display directly beneath your code cells in Jupyter
%matplotlib inline

import glob
import itertools
import os
import re
import matplotlib.pyplot as plt
import matplotlib.cm as cm
import numpy as np
import seaborn as sns
import serpentTools
import pandas as pd


# ==============================================================================
# 1. ENVIRONMENT AND PATH STRUCTURE CONFIGURATION
# ==============================================================================

# ?? Wrapped in quotes so Python treats it as a string variable

file_name = "caesar_res.m"
excel_file_name = f"Summary_Report_{file_name}.xlsx"

# Define target files to parse.
# ?? Added 'f' before quotes to allow variable injection {...}
# ?? Retained 'r' for raw text so Windows backslashes don't escape characters
FILE_PATHS = [
    fr'C:\Users\KINGS_PC\data\{file_name}'
]

# Set the foundational root tree directory for saving outputs
BASE_OUTPUT_FOLDER = fr"C:\Users\KINGS_PC\data\results\{file_name}"


# ==============================================================================
# 2. DICTIONARIES AND PHYSICS METADATA
# ==============================================================================
# Enhanced metadata definitions with embedded LaTeX styling for standard line plots
XS_META = {
    'infTot':      {'unit': r'cm$^{-1}$', 'symbol': r'$\Sigma_t$',      'desc': 'Total Macroscopic Cross Section'},
    'infAbs':      {'unit': r'cm$^{-1}$', 'symbol': r'$\Sigma_a$',      'desc': 'Absorption Macroscopic Cross Section'},
    'infDiffcoef': {'unit': 'cm',         'symbol': r'$D$',             'desc': 'Diffusion Coefficient'},
    'infKappa':    {'unit': 'MeV/cm',     'symbol': r'$\kappa\Sigma_f$', 'desc': 'Energy Release per Fission'},
    'infNsf':      {'unit': r'cm$^{-1}$', 'symbol': r'$\nu\Sigma_f$',    'desc': 'Nu-Fission Cross Section'},
    'infChit':     {'unit': 'unitless',   'symbol': r'$\chi_t$',        'desc': 'Total Fission Spectrum'},
    'infTranspxs': {'unit': r'cm$^{-1}$', 'symbol': r'$\Sigma_{tr}$',    'desc': 'Transport Macroscopic Cross Section'},
}

# Microscopic energy thresholds used as boundaries for shading line plots
X_MIN, THERMAL2_GROUP, THERMAL_GROUP, RESONANCE_GROUP, FAST_GROUP, X_MAX = (
    3.0e-9, 0.0000000625, 0.000004, 0.000912, 19.6, 20.0
)

# ==============================================================================
# 3. PROCESSING REPETITION PIPELINE LOOP
# ==============================================================================
for file_path in FILE_PATHS:
    if not os.path.exists(file_path):
        print(f"? Target result track file not found: {file_path}")
        continue

    print(f"\n?? Loading and Parsing Serpent Data Block: {file_path}")
    res = serpentTools.read(file_path)

    # --------------------------------------------------------------------------
    # NEW: Auto-detect every universe present in the result file
    # res.universes is keyed by (universe_name, burnup, step) tuples
    # --------------------------------------------------------------------------
    try:
        uni_names = sorted(set(key[0] for key in res.universes.keys()))
    except Exception as e:
        print(f"?? Could not auto-detect universes ({e}); falling back to default list.")
        uni_names = ["101B"]

    if not uni_names:
        print("?? No universes found in this result file ? skipping.")
        continue

    print(f"?? Universes detected: {uni_names}")

    # B. Extract Energy Group Count dynamically from file path nomenclature
    # Matches patterns like 172G, 33G, 20G, etc.
    group_match = re.search(r'(\d+)\s*[Gg](?:roups)?', file_path)
    if group_match:
        num_groups = int(group_match.group(1))
        group_label = f"{num_groups} Groups"
    else:
        num_groups = 33  # Safe mathematical fallback if no regex match succeeds
        group_label = "Multi-Group"

    # A. Extract the Method Label (ADI, ADO, or Fallback Unknown)
    if "ADI" in file_path:
        method_label = "ADI"
    elif "ADO" in file_path:
        method_label = "ADO"
    else:
        method_label = group_label

    # C. Establish localized, non-conflicting nested directories
    output_folder = os.path.join(BASE_OUTPUT_FOLDER, f"{num_groups}G", "XS", method_label)
    os.makedirs(output_folder, exist_ok=True)
    print(f"?? Output Target Subfolder Resolved: {output_folder}")

    # Pre-fetch each universe object once so we don't re-parse it per XS category
    universe_objects = {}
    for uni_name in uni_names:
        try:
            universe_objects[uni_name] = res.getUniv(uni_name, index=0)
        except Exception as e:
            print(f"?? Could not load universe '{uni_name}': {e}")

    # Consistent color per universe across ALL plots in this file
    color_cycle = cm.tab10(np.linspace(0, 1, max(len(universe_objects), 1)))
    uni_colors = {name: color_cycle[i] for i, name in enumerate(universe_objects.keys())}

    # --------------------------------------------------------------------------
    # TASK I: GENERATE CONTINUOUS MULTI-GROUP LINE PLOTS ? ALL UNIVERSES OVERLAID
    # --------------------------------------------------------------------------
    print("?? Generating continuous cross-section plots (all universes overlaid)...")
    for xs, info in XS_META.items():
        plt.style.use('seaborn-v0_8-paper')
        fig, ax = plt.subplots(figsize=(10, 6), dpi=300)

        # Plot one line per universe on the SAME axes
        for uni_name, uni in universe_objects.items():
            try:
                uni.plot(xs, ax=ax, color=uni_colors[uni_name], lw=1.5, label=f'{uni_name}')
            except Exception as e:
                print(f"?? Skipping {xs} for universe {uni_name}: {e}")

        # Add backdrop colored structural boundary blocks (drawn once, shared)
        ax.axvspan(X_MIN, THERMAL_GROUP, color='royalblue', alpha=0.1, label='Thermal')
        ax.axvspan(THERMAL_GROUP, RESONANCE_GROUP, color='goldenrod', alpha=0.1, label='Resonance')
        ax.axvspan(RESONANCE_GROUP, FAST_GROUP, color='crimson', alpha=0.1, label='Fast')

        # Add precise engineering line guides
        line_color = '#333333'
        thermal2_color = '#4682B4'
        ax.axvline(THERMAL2_GROUP, color=thermal2_color, ls='--', lw=1, alpha=0.7, label='6.25E-8')
        ax.axvline(THERMAL_GROUP,   color=line_color, ls='--', lw=1, alpha=0.7)
        ax.axvline(RESONANCE_GROUP, color=line_color, ls='--', lw=1, alpha=0.7)
        ax.axvline(FAST_GROUP,      color=line_color, ls='--', lw=1, alpha=0.7)

        # Standard layout formatting
        ax.set_xlim(X_MIN, X_MAX)
        ax.set_xscale('log')
        if xs not in ['infChit', 'infDiffcoef']:
            ax.set_yscale('log')

        ax.grid(True, which="both", ls="-", alpha=0.2)
        ax.set_xlabel('Energy [MeV]', fontsize=12)
        ax.set_ylabel(f'{info["symbol"]} [{info["unit"]}]', fontsize=12)
        ax.set_title(
            f'{info["desc"]}/{xs} ? All Universes ({group_label}, {method_label})',
            fontsize=14, pad=15
        )
        ax.legend(loc='best', frameon=True, facecolor='white', framealpha=1, fontsize=8, ncol=2)
        plt.tight_layout()

        # Save and draw to cell ? ONE file per XS category (not per universe)
        line_file_name = f"{xs}_AllUniverses_{method_label}.png"
        line_save_path = os.path.join(output_folder, line_file_name)
        plt.savefig(line_save_path, dpi=300, bbox_inches='tight')
        plt.show()

    # --------------------------------------------------------------------------
    # TASK II: EXTRACT, SHAPE, AND PLOT SCATTERING PRODUCTION HEATMAP MATRIX
    # (kept PER UNIVERSE ? heatmaps can't be meaningfully overlaid)
    # --------------------------------------------------------------------------
    matrix_name = 'infSp0'
    print(f"??? Extracting and formatting {matrix_name} transfer scattering grid (per universe)...")

    for uni_name, uni in universe_objects.items():
        try:
            raw_matrix = uni.get(matrix_name)

            # Flatten and safely determine dimensions dynamically
            scat_values = raw_matrix.reshape(num_groups + 1, num_groups + 1)

            plt.style.use('seaborn-v0_8-paper')
            fig, ax = plt.subplots(figsize=(10, 8), dpi=300)

            sns.heatmap(
                scat_values,
                annot=False,
                cmap='viridis',
                cbar_kws={'label': r'Scattering Cross Section [cm$^{-1}$]'},
                ax=ax
            )

            if num_groups > 50:
                tick_spacing = 20
            elif num_groups > 20:
                tick_spacing = 5
            else:
                tick_spacing = 2

            tick_positions = np.arange(0, num_groups, tick_spacing)
            tick_labels = np.arange(1, num_groups + 1, tick_spacing)

            ax.set_xticks(tick_positions + 0.5)
            ax.set_xticklabels(tick_labels)
            ax.set_yticks(tick_positions + 0.5)
            ax.set_yticklabels(tick_labels)

            ax.set_title(
                f'P0 Scattering Production Matrix ({matrix_name})\n'
                f'Universe {uni_name} ? {group_label} Structure ({method_label})',
                fontsize=14, pad=15
            )
            ax.set_xlabel('To Group (Incoming / g\')', fontsize=12)
            ax.set_ylabel('From Group (Outgoing / g)', fontsize=12)
            plt.tight_layout()

            matrix_file_name = f"{matrix_name}_Matrix_Plot_{uni_name}_{method_label}.png"
            matrix_save_path = os.path.join(output_folder, matrix_file_name)
            plt.savefig(matrix_save_path, dpi=300, bbox_inches='tight')
            plt.show()
            print(f"? Matrix plot for universe {uni_name} saved to: {matrix_save_path}")

        except Exception as e:
            print(f"?? Skipping matrix generation for universe {uni_name}. Reason: {e}")

    # D. Display core analytical data summaries to console output
    print(f"\n?? Summary Stats Block for current run:")
    print(f"   -> Serpent Code Version: {res.metadata.get('version', 'N/A')}")
    print(f"   -> Decay Data Path Reference: {res.metadata.get('decayDataFilePath', 'N/A')}")
    print(f"   -> Total Pop: {res.metadata.get('pop')} | Skips: {res.metadata.get('skip')} | Cycles: {res.metadata.get('cycles')}\n")

print("?? All multi-group overlay charts and per-universe matrix heatmaps have been successfully processed!")


# --------------------------------------------------------------------------
# TASK III: EXPORT COMPREHENSIVE REACTION RATES & KINETICS TO EXCEL
# (unaffected by the universe loop ? res-level data, not universe-specific)
# -------------------------------------------------------------------------
print("?? Compiling and exporting comprehensive reactor metrics to Excel...")

# ?? This saves it in the exact same directory as your plots
excel_save_path = os.path.join(output_folder, excel_file_name)

# 1. Define standard Serpent unit mappings for all your keys
unit_mapping = {
    # Criticality
    'absKeff': 'dimensionless', 'absKinf': 'dimensionless', 'anaKeff': 'dimensionless',
    'colKeff': 'dimensionless', 'impKeff': 'dimensionless', 'sixFfKeff': 'dimensionless', 'sixFfKinf': 'dimensionless',

    # Kinetics & Precursors
    'adjIfpAnaBetaEff': 'dimensionless', 'adjIfpAnaLambda': 's^-1', 'adjIfpGenTime': 's',
    'adjIfpImpBetaEff': 'dimensionless', 'adjIfpImpLambda': 's^-1', 'adjIfpLifetime': 's', 'adjIfpRossiAlpha': 's^-1',
    'adjMeulekampBetaEff': 'dimensionless', 'adjMeulekampLambda': 's^-1',
    'adjNauchiBetaEff': 'dimensionless', 'adjNauchiGenTime': 's', 'adjNauchiLambda': 's^-1', 'adjNauchiLifetime': 's',
    'adjPertBetaEff': 'dimensionless', 'adjPertGenTime': 's', 'adjPertLifetime': 's', 'adjPertRossiAlpha': 's^-1',
    'fwdAnaBetaZero': 'dimensionless', 'fwdAnaLambda': 's^-1', 'precursorGroups': 'count', 'anaDelayedEmtime': 's',

    # Reaction Rates
    'totPower': 'W', 'totPowdens': 'W/cm3', 'totFlux': 'n-cm/s', 'totRr': 'reactions/s',
    'totGenrate': 'n/s', 'totFissrate': 'fissions/s', 'totCaptrate': 'captures/s', 'totAbsrate': 'abs/s',
    'totSrcrate': 'n/s', 'totLeakrate': 'n/s', 'albedoLeakrate': 'n/s', 'totLossrate': 'n/s',
    'totCutrate': 'n/s', 'totPhotonProdrate': 'photons/s', 'geomAlbedo': 'dimensionless', 'conversionRatio': 'dimensionless',

    # Mass
    'iniFmass': 'g', 'totFmass': 'g',

    # Balance
    'balaLossNeutronCapt': 'n/s', 'balaLossNeutronCut': 'n/s', 'balaLossNeutronErr': 'n/s', 'balaLossNeutronFiss': 'n/s',
    'balaLossNeutronLeak': 'n/s', 'balaLossNeutronTot': 'n/s', 'balaNeutronDiff': 'n/s', 'balaSrcNeutronFiss': 'n/s',
    'balaSrcNeutronNxn': 'n/s', 'balaSrcNeutronSrc': 'n/s', 'balaSrcNeutronTot': 'n/s', 'balaSrcNeutronVr': 'n/s',

    # Physics
    'anaAfge': 'MeV', 'anaAlf': 'MeV', 'anaEalf': 'MeV', 'anaInvSpd': 's/cm', 'anaSlowTime': 's',
    'anaThermFrac': 'dimensionless', 'anaThermTime': 's', 'impAfge': 'MeV', 'impAlf': 'MeV', 'impEalf': 'MeV',
    'nubar': 'n/fission', 'neutronEmax': 'MeV', 'neutronEmin': 'MeV', 'neutronErgNe': 'count', 'neutronErgTol': 'dimensionless',
    'sixFfEpsilon': 'dimensionless', 'sixFfEta': 'dimensionless', 'sixFfF': 'dimensionless', 'sixFfLf': 'dimensionless',
    'sixFfLt': 'dimensionless', 'sixFfP': 'dimensionless', 'edepCaptE': 'MeV', 'edepComp': 'MeV',
    'edepDelayed': 'MeV', 'edepKeffCorr': 'dimensionless', 'edepLocalEgd': 'MeV', 'edepMode': 'dimensionless', 'fisse': 'MeV',

    # Depletion
    'totActivity': 'Bq', 'totDecayHeat': 'W', 'ingestionToxicity': 'Sv', 'inhalationToxicity': 'Sv',
    'actinideActivity': 'Bq', 'actinideDecayHeat': 'W', 'actinideIngTox': 'Sv', 'actinideInhTox': 'Sv',
    'fissionProductActivity': 'Bq', 'fissionProductDecayHeat': 'W', 'fissionProductIngTox': 'Sv', 'fissionProductInhTox': 'Sv',
    'cs134Activity': 'Bq', 'cs137Activity': 'Bq', 'i131Activity': 'Bq', 'i132Activity': 'Bq', 'sr90Activity': 'Bq',
    'te132Activity': 'Bq', 'th232Capt': 'captures/s', 'th232Fiss': 'fissions/s', 'u233Capt': 'captures/s', 'u233Fiss': 'fissions/s',
    'totSfRate': 'fissions/s', 'totTransmuRea': 'reactions/s', 'alphaDecaySource': 'particles/s',
    'electronDecaySource': 'particles/s', 'neutronDecaySource': 'particles/s', 'photonDecaySource': 'particles/s',

    # Tracking
    'avgRealCol': 'per history', 'avgSurfCross': 'per history', 'avgTrackingLoops': 'count', 'avgTracks': 'per history',
    'avgVirtCol': 'per history', 'cellSearchFrac': 'dimensionless', 'cycleIdx': 'count', 'ifpChainLength': 'count',
    'lostParticles': 'count', 'meanPopSize': 'count', 'meanPopWgt': 'dimensionless', 'sampleCapt': 'count',
    'sampleFiss': 'count', 'sampleScatt': 'count', 'simulatedHistories': 'count', 'simulationCompleted': 'boolean',
    'totCells': 'count', 'totColEff': 'dimensionless', 'totDecayNuclides': 'count', 'totDosimetryNuclides': 'count',
    'totNuclides': 'count', 'totPhotonNuclides': 'count', 'totReaChannels': 'count', 'totTransportNuclides': 'count', 'unionCells': 'count',

    # XS Handling & Perf
    'dopplerPreprocessor': 'dimensionless', 'minMacroxs': 'cm^-1', 'reaSamplingEff': 'dimensionless', 'reaSamplingFail': 'count',
    'tmsFailStat': 'count', 'tmsMode': 'dimensionless', 'tmsSamplingEff': 'dimensionless', 'useDbrc': 'boolean',
    'useDelnu': 'boolean', 'useUres': 'boolean', 'uresAvail': 'boolean', 'uresDiluCut': 'dimensionless',
    'uresEmax': 'MeV', 'uresEmin': 'MeV', 'uresUsed': 'boolean', 'dtEff': 'dimensionless', 'dtFrac': 'dimensionless',
    'dtThresh': 'dimensionless', 'stFrac': 'dimensionless', 'allocMemsize': 'MB', 'availMem': 'MB',
    'cpuUsage': '%', 'estimatedRunningTime': 's', 'ifcMemsize': 'MB', 'matMemsize': 'MB', 'memsize': 'MB',
    'miscMemsize': 'MB', 'mpiOverheadTime': 's', 'ompParallelFrac': 'dimensionless', 'processTime': 's',
    'resMemsize': 'MB', 'runningTime': 's', 'totCpuTime': 's', 'transportCpuUsage': '%', 'transportCycleTime': 's',
    'unknownMemsize': 'MB', 'unusedMemsize': 'MB', 'xsMemsize': 'MB', 'normCoef': 'dimensionless'
}

# 2. Re-use your categorized configurations
sheet_categories = {
    'Criticality': ['absKeff', 'absKinf', 'anaKeff', 'colKeff', 'impKeff', 'sixFfKeff', 'sixFfKinf'],
    'Kinetics & Precursors': ['adjIfpAnaBetaEff', 'adjIfpAnaLambda', 'adjIfpGenTime', 'adjIfpImpBetaEff', 'adjIfpImpLambda', 'adjIfpLifetime', 'adjIfpRossiAlpha', 'adjMeulekampBetaEff', 'adjMeulekampLambda', 'adjNauchiBetaEff', 'adjNauchiGenTime', 'adjNauchiLambda', 'adjNauchiLifetime', 'adjPertBetaEff', 'adjPertGenTime', 'adjPertLifetime', 'adjPertRossiAlpha', 'fwdAnaBetaZero', 'fwdAnaLambda', 'precursorGroups', 'anaDelayedEmtime'],
    'Reaction Rates': ['totPower', 'totPowdens', 'totFlux', 'totRr', 'totGenrate', 'totFissrate', 'totCaptrate', 'totAbsrate', 'totSrcrate', 'totLeakrate', 'albedoLeakrate', 'totLossrate', 'totCutrate', 'totPhotonProdrate', 'geomAlbedo', 'conversionRatio'],
    'Mass & Inventory': ['iniFmass', 'totFmass'],
    'Neutron Balance': ['balaLossNeutronCapt', 'balaLossNeutronCut', 'balaLossNeutronErr', 'balaLossNeutronFiss', 'balaLossNeutronLeak', 'balaLossNeutronTot', 'balaNeutronDiff', 'balaSrcNeutronFiss', 'balaSrcNeutronNxn', 'balaSrcNeutronSrc', 'balaSrcNeutronTot', 'balaSrcNeutronVr'],
    'Spectral Physics': ['anaAfge', 'anaAlf', 'anaEalf', 'anaInvSpd', 'anaSlowTime', 'anaThermFrac', 'anaThermTime', 'impAfge', 'impAlf', 'impEalf', 'nubar', 'neutronEmax', 'neutronEmin', 'neutronErgNe', 'neutronErgTol', 'sixFfEpsilon', 'sixFfEta', 'sixFfF', 'sixFfLf', 'sixFfLt', 'sixFfP', 'edepCaptE', 'edepComp', 'edepDelayed', 'edepKeffCorr', 'edepLocalEgd', 'edepMode', 'fisse'],
    'Depletion & Activity': ['totActivity', 'totDecayHeat', 'ingestionToxicity', 'inhalationToxicity', 'actinideActivity', 'actinideDecayHeat', 'actinideIngTox', 'actinideInhTox', 'fissionProductActivity', 'fissionProductDecayHeat', 'fissionProductIngTox', 'fissionProductInhTox', 'cs134Activity', 'cs137Activity', 'i131Activity', 'i132Activity', 'sr90Activity', 'te132Activity', 'th232Capt', 'th232Fiss', 'u233Capt', 'u233Fiss', 'totSfRate', 'totTransmuRea', 'alphaDecaySource', 'electronDecaySource', 'neutronDecaySource', 'photonDecaySource'],
    'Tracking & Statistics': ['avgRealCol', 'avgSurfCross', 'avgTrackingLoops', 'avgTracks', 'avgVirtCol', 'cellSearchFrac', 'cycleIdx', 'ifpChainLength', 'lostParticles', 'meanPopSize', 'meanPopWgt', 'sampleCapt', 'sampleFiss', 'sampleScatt', 'simulatedHistories', 'simulationCompleted', 'totCells', 'totColEff', 'totDecayNuclides', 'totDosimetryNuclides', 'totNuclides', 'totPhotonNuclides', 'totReaChannels', 'totTransportNuclides', 'unionCells'],
    'XS & Temperature Handling': ['dopplerPreprocessor', 'minMacroxs', 'reaSamplingEff', 'reaSamplingFail', 'tmsFailStat', 'tmsMode', 'tmsSamplingEff', 'useDbrc', 'useDelnu', 'useUres', 'uresAvail', 'uresDiluCut', 'uresEmax', 'uresEmin', 'uresUsed', 'dtEff', 'dtFrac', 'dtThresh', 'stFrac'],
    'Performance & Memory': [ 'allocMemsize', 'availMem', 'cpuUsage', 'estimatedRunningTime', 'ifcMemsize', 'matMemsize',
        'memsize', 'miscMemsize', 'mpiOverheadTime', 'ompParallelFrac', 'processTime', 'resMemsize',
        'runningTime', 'totCpuTime', 'transportCpuUsage', 'transportCycleTime', 'unknownMemsize',
        'unusedMemsize', 'xsMemsize', 'normCoef']
}

with pd.ExcelWriter(excel_save_path, engine='openpyxl') as writer:
    for sheet_name, keys in sheet_categories.items():
        sheet_rows = []

        for key in keys:
            if key not in res.resdata:
                continue

            data = res.resdata[key]
            unit = unit_mapping.get(key, 'unknown')  # Pull unit string safely

            # Arrays
            if isinstance(data, (list, np.ndarray, pd.Series)) and len(data) > 0:
                values = data[0::2]
                errors = data[1::2] if len(data) > 1 else [0.0]

                sheet_rows.append({
                    'Parameter': key,
                    'Component': 'Total / System',
                    'Value': values[0] if len(values) > 0 else np.nan,
                    'Relative Error': errors[0] if len(errors) > 0 else 0.0,
                    'Unit': unit
                })

                if len(values) > 1:
                    for idx, (val, err) in enumerate(zip(values[1:], errors[1:]), start=1):
                        sheet_rows.append({
                            'Parameter': key,
                            'Component': f'Group/Sub-index {idx}',
                            'Value': val,
                            'Relative Error': err,
                            'Unit': unit
                        })
            # Scalars
            else:
                sheet_rows.append({
                    'Parameter': key,
                    'Component': 'Scalar Metric',
                    'Value': data,
                    'Relative Error': 0.0,
                    'Unit': unit
                })

        # Write to sheet if data exists (This must be OUTSIDE the 'for key in keys:' loop)
        if sheet_rows:
            df_sheet = pd.DataFrame(sheet_rows)

            # Reorder columns slightly for scannability
            df_sheet = df_sheet[['Parameter', 'Component', 'Value', 'Relative Error', 'Unit']]

            # Save the dataframe to the Excel sheet
            df_sheet.to_excel(writer, sheet_name=sheet_name, index=False)


print()
print(f"? Master file successfully exported to '{excel_file_name}' complete with physical units!")
# Print the absolute folder directory and open it automatically
print(f"?? Folder path: {os.path.abspath(output_folder)}")
os.startfile(output_folder)