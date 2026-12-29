"""FileSure's observed response fields. Unused fields are discarded."""

from pydantic import BaseModel

Amount = str | int | float


class SandboxEntry(BaseModel):
    cin: str | None = None
    llpin: str | None = None


class SandboxData(BaseModel):
    companies: list[SandboxEntry]


class SandboxResponse(BaseModel):
    data: SandboxData


class Address(BaseModel):
    streetAddress: str | None = None
    addressType: str | None = None
    officeType: str | None = None
    locality: str | None = None
    district: str | None = None
    city: str | None = None
    state: str | None = None
    postalCode: str | None = None
    country: str | None = None


class CommonData(BaseModel):
    ucin: str | None = None
    company_name: str | None = None
    status: str | None = None
    class_of_company: str | None = None
    date_of_incorporation: str | None = None
    authorised_capital: Amount | None = None
    paid_up_capital: Amount | None = None
    obligated_contribution: Amount | None = None


class CompanyData(BaseModel):
    CIN: str | None = None
    company: str | None = None
    llpStatus: str | None = None
    classOfCompany: str | None = None
    dateOfIncorporation: str | None = None
    authorisedCapital: Amount | None = None
    paidUpCapital: Amount | None = None
    paidupCapital: Amount | None = None
    totalObligationOfContribution: Amount | None = None
    MCAMDSCompanyAddress: list[Address] | None = None


class MasterData(BaseModel):
    commonData: CommonData | None = None
    companyData: CompanyData | None = None


class CinHistoryEntry(BaseModel):
    oldCin: str | None = None


class DetailData(BaseModel):
    cin: str | None = None
    company: str | None = None
    masterData: MasterData | None = None
    cinHistory: list[CinHistoryEntry] | None = None


class DetailMeta(BaseModel):
    updatedAt: str | None = None


class DetailResponse(BaseModel):
    data: DetailData
    meta: DetailMeta | None = None
