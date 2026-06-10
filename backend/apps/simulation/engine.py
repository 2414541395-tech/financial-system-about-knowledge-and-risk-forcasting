import numpy as np
import pandas as pd
from apps.data_core.models import Country, MarketData
from apps.knowledge.models import CrisisEvent


class SimulationEngine:
    TRANSMISSION_FACTOR = 1.2
    BETA_COEFFICIENT = 3.5
    VIX_IMPACT_FACTOR = 0.08

    def __init__(self):
        self.countries = list(Country.objects.all())
        self.country_ids = [c.id for c in self.countries]
        self._country_map = {c.id: c for c in self.countries}

    def load_correlation_matrix(self, crisis_event_id=None):
        if crisis_event_id:
            try:
                crisis = CrisisEvent.objects.get(id=crisis_event_id)
                df = self._get_returns_in_range(crisis.start_date, crisis.end_date)
            except CrisisEvent.DoesNotExist:
                df = None
        else:
            df = self._get_returns_in_range()

        if df is None or df.empty:
            return self._fallback_matrix()

        corr = df.corr().fillna(0)
        ids_in_data = [int(c) for c in corr.columns]
        codes = []
        for cid in ids_in_data:
            c = self._country_map.get(cid)
            codes.append(c.code if c else str(cid))

        return {
            'countries': codes,
            'country_ids': ids_in_data,
            'matrix': corr.values.tolist(),
        }

    def _get_returns_in_range(self, start_date=None, end_date=None):
        qs = MarketData.objects.filter(data_type='stock_index').order_by('record_date')
        if start_date:
            qs = qs.filter(record_date__gte=start_date)
        if end_date:
            qs = qs.filter(record_date__lte=end_date)

        rows = list(qs.values('country_id', 'record_date', 'close_price'))
        if not rows:
            return None

        df = pd.DataFrame(rows)
        pivoted = df.pivot(index='record_date', columns='country_id', values='close_price')
        pivoted = pivoted.dropna(axis=1, how='all')
        returns = pivoted.pct_change().dropna(how='all')
        return returns

    def _fallback_matrix(self):
        n = len(self.countries)
        matrix = np.eye(n).tolist()
        codes = [c.code for c in self.countries]
        ids = [c.id for c in self.countries]

        for i in range(n):
            for j in range(i + 1, n):
                same_region = self.countries[i].region == self.countries[j].region
                corr = round(np.random.uniform(0.5, 0.8) if same_region else np.random.uniform(0.2, 0.5), 4)
                matrix[i][j] = corr
                matrix[j][i] = corr

        return {
            'countries': codes,
            'country_ids': ids,
            'matrix': matrix,
        }

    def run_simulation(self, base_crisis_id, shock_country_id, custom_params):
        corr_data = self.load_correlation_matrix(base_crisis_id)
        corr_matrix = np.array(corr_data['matrix'])
        ids_in_corr = corr_data['country_ids']

        # map shock country to index in correlation matrix
        try:
            shock_idx = ids_in_corr.index(shock_country_id)
        except ValueError:
            shock_idx = 0

        gdp_shock = custom_params.get('gdp_shock', -3.0)
        rate_change = custom_params.get('rate_change', 1.0)
        vix_spike = custom_params.get('vix_spike', 30.0)

        shock_intensity = abs(gdp_shock) * 0.5 + abs(rate_change) * 0.3 + (vix_spike / 40) * 0.2

        results = []
        for i, cid in enumerate(ids_in_corr):
            if cid == shock_country_id:
                continue
            country = self._country_map.get(cid)
            if not country:
                continue

            correlation = float(corr_matrix[shock_idx][i])

            gdp_impact = gdp_shock * correlation * self.TRANSMISSION_FACTOR
            gdp_impact += (rate_change * 0.3) * correlation
            gdp_impact += (vix_spike - 20) * self.VIX_IMPACT_FACTOR * correlation

            index_drop = gdp_impact * self.BETA_COEFFICIENT
            probability = self._estimate_probability(gdp_impact, correlation, shock_intensity)
            risk_level = self._classify_risk(probability)

            results.append({
                'country': {
                    'id': country.id,
                    'name': country.name,
                    'code': country.code,
                    'flag_emoji': country.flag_emoji,
                    'region': country.region,
                },
                'correlation': round(correlation, 4),
                'gdp_impact': round(gdp_impact, 2),
                'index_drop': round(index_drop, 2),
                'probability': round(probability, 4),
                'risk_level': risk_level,
            })

        results.sort(key=lambda x: abs(x['gdp_impact']), reverse=True)

        shock_country = self._country_map.get(shock_country_id)
        propagation = self._generate_propagation(shock_country, results)

        return {
            'shock_source': {
                'id': shock_country_id,
                'name': shock_country.name if shock_country else '',
                'code': shock_country.code if shock_country else '',
                'flag_emoji': shock_country.flag_emoji if shock_country else '',
            },
            'results': results,
            'correlation_matrix': corr_data,
            'propagation_path': propagation,
            'shock_intensity': round(shock_intensity, 2),
        }

    def _estimate_probability(self, gdp_impact, correlation, shock_intensity):
        base_prob = 0.1
        impact_factor = min(abs(gdp_impact) / 10, 1.0) * 0.5
        corr_factor = abs(correlation) * 0.3
        shock_factor = min(shock_intensity / 10, 1.0) * 0.2
        probability = base_prob + impact_factor + corr_factor + shock_factor
        return min(max(probability, 0.01), 0.99)

    def _classify_risk(self, probability):
        if probability >= 0.7:
            return 'critical'
        elif probability >= 0.5:
            return 'high'
        elif probability >= 0.3:
            return 'medium'
        else:
            return 'low'

    def _generate_propagation(self, shock_country, results):
        if not shock_country:
            return {'nodes': [], 'links': []}

        nodes = [{'name': f'{shock_country.name}(冲击源)'}]
        links = []
        for r in results[:6]:
            target_name = r['country']['name']
            if target_name not in [n['name'] for n in nodes]:
                nodes.append({'name': target_name})
            links.append({
                'source': f'{shock_country.name}(冲击源)',
                'target': target_name,
                'value': round(abs(r['gdp_impact']), 2),
            })

        return {'nodes': nodes, 'links': links}
