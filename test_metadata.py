import unittest
from unittest.mock import patch

import wbgapi as wb


def record(concept, identifier, value):
    row = wb.Metadata(concept, identifier, None)
    row.metadata[concept] = value
    return row


@patch.object(wb.source, 'has_metadata', return_value=True)
@patch.object(wb, 'metadata')
class MetadataTests(unittest.TestCase):
    def test_economy_series(self, metadata, has_metadata):
        series = ['EG.ELC.ACCS.RU.ZS', 'IT.NET.USER.ZS']
        metadata.side_effect = [
            [record('Country', 'IND', 'India')],
            [record('Country-Series', 'IND~' + series[0], 'Census'),
             record('Country-Series', 'IND~' + series[1], 'Survey')],
        ]

        row = wb.economy.metadata.get('IND', series=series)

        self.assertEqual(row.series, {series[0]: 'Census', series[1]: 'Survey'})
        self.assertEqual(metadata.call_args.kwargs['series'],
                         'IND~EG.ELC.ACCS.RU.ZS;IND~IT.NET.USER.ZS')

    def test_series_time(self, metadata, has_metadata):
        series = 'EG.ELC.ACCS.RU.ZS'
        metadata.side_effect = [
            [record('Series', series, 'Rural electricity access')],
            [record('Series-Time', series + '~YR2020', 'Estimate')],
        ]

        row = wb.series.metadata.get(series, time='YR2020')

        self.assertEqual(row.time, {'YR2020': 'Estimate'})
        self.assertEqual(metadata.call_args.kwargs['series'], series + '~YR2020')
