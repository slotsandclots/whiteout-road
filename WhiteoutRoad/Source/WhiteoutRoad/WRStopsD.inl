// More of the stops of events_more.json: s_machines, s_pawn, s_bell, s_vault. Included by WRStops.inl, whose FWRStop has the places, the light and the onlookers. docs/moments.md, "The stops".

struct FWRStopD : FWRStop
{
	using FWRStop::FWRStop;
	/** Which of them have scenes of their own. */
	static bool Has(const FString& Id)
	{
		for (const TCHAR* X : { TEXT("") }) { if (Id == X) { return true; } }
		return false;
	}
	void Intro(const FString& Id);
	void Outcome(const FString& Id, const FString& ChoiceId, const FString& Text);
};

void FWRStopD::Intro(const FString& Id)
{
}

void FWRStopD::Outcome(const FString& Id, const FString& ChoiceId, const FString& Text)
{
}
