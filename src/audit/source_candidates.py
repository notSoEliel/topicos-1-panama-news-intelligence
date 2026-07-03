"""Candidatos iniciales para auditoria de medios panamenos."""

from dataclasses import dataclass


@dataclass(frozen=True)
class SourceCandidate:
    key: str
    name: str
    base_url: str
    expected_sections: tuple[str, ...] = ()


SOURCE_CANDIDATES: tuple[SourceCandidate, ...] = (
    SourceCandidate("tvn", "TVN", "https://www.tvn-2.com", ("nacionales", "politica", "economia")),
    SourceCandidate("telemetro", "Telemetro", "https://www.telemetro.com", ("nacionales", "actualidad", "politica")),
    SourceCandidate("la_prensa", "La Prensa", "https://www.prensa.com", ("politica", "judiciales", "economia")),
    SourceCandidate("panama_america", "Panama America", "https://www.panamaamerica.com.pa", ("politica", "sociedad", "sucesos")),
    SourceCandidate("mi_diario", "Mi Diario", "https://www.midiario.com", ("nacionales", "policiales", "loterias")),
    SourceCandidate("en_segundos", "En Segundos", "https://ensegundos.com.pa", ("nacionales", "politica", "mundo")),
    SourceCandidate("metro_libre", "Metro Libre", "https://www.metrolibre.com", ("nacionales", "politica", "economia")),
    SourceCandidate("el_siglo", "El Siglo", "https://elsiglo.com.pa", ("panama", "cronica-roja", "deportes")),
    SourceCandidate("la_estrella", "La Estrella de Panama", "https://www.laestrella.com.pa", ("panama", "politica", "economia")),
)
