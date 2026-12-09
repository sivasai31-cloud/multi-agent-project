import jsPDF from 'jspdf';
import autoTable from 'jspdf-autotable';
import type { FinalTravelPlan } from '../types/travel';

export function downloadTravelPlanPdf(plan: FinalTravelPlan): void {
  const doc = new jsPDF({ unit: 'pt', format: 'a4' });
  const cur = plan.request.currency || 'USD';

  // Header
  doc.setFillColor(15, 23, 42);
  doc.rect(0, 0, 595, 92, 'F');
  doc.setTextColor(255, 255, 255);
  doc.setFontSize(20);
  doc.text(`VoyageAI Travel Plan: ${plan.destination_plan.destination_name}`, 40, 42);
  doc.setFontSize(10);
  doc.setTextColor(148, 163, 184);
  doc.text(
    `${plan.request.starting_location} -> ${plan.destination_plan.destination_name}  |  ${plan.request.departure_date} to ${plan.request.return_date}  |  ${plan.request.num_travelers} Traveler(s)`,
    40,
    66
  );

  let y = 116;
  doc.setTextColor(15, 23, 42);
  doc.setFontSize(13);
  doc.text('Coordinator Executive Summary', 40, y);
  y += 16;
  doc.setFontSize(10);
  const summaryLines = doc.splitTextToSize(plan.coordinator_summary || plan.destination_plan.summary, 515);
  doc.text(summaryLines, 40, y);
  y += summaryLines.length * 14 + 16;

  // Budget Table
  doc.setFontSize(13);
  doc.text('Budget Breakdown', 40, y);
  y += 8;
  autoTable(doc, {
    startY: y,
    head: [['Category', `Amount (${cur})`]],
    body: [
      ['Intercity Transportation', `${plan.budget_plan.transportation_budget.toFixed(2)}`],
      ['Accommodation', `${plan.budget_plan.accommodation_budget.toFixed(2)}`],
      ['Food & Dining', `${plan.budget_plan.food_budget.toFixed(2)}`],
      ['Activities & Attractions', `${plan.budget_plan.activity_budget.toFixed(2)}`],
      ['Local Transport', `${plan.budget_plan.local_transport_budget.toFixed(2)}`],
      ['Miscellaneous', `${plan.budget_plan.miscellaneous_expenses.toFixed(2)}`],
      ['Emergency Reserve (10%)', `${plan.budget_plan.emergency_reserve.toFixed(2)}`],
      ['Total Estimated Cost', `${plan.budget_plan.total_estimated_cost.toFixed(2)}`],
      ['User Total Budget', `${plan.budget_plan.total_budget.toFixed(2)}`],
      ['Remaining Budget', `${plan.budget_plan.remaining_budget.toFixed(2)}`],
    ],
    theme: 'striped',
    headStyles: { fillColor: [14, 116, 144] },
    margin: { left: 40, right: 40 },
  });

  y = (doc as unknown as { lastAutoTable: { finalY: number } }).lastAutoTable.finalY + 22;

  // Selected Hotel
  if (plan.hotel_plan.selected_hotel) {
    if (y > 680) {
      doc.addPage();
      y = 48;
    }
    const h = plan.hotel_plan.selected_hotel;
    doc.setFontSize(13);
    doc.text('Selected Accommodation', 40, y);
    y += 15;
    doc.setFontSize(10);
    doc.text(
      `${h.name} (${h.accommodation_type}) — ${cur} ${h.price_per_night.toFixed(2)}/night | Total: ${cur} ${h.total_accommodation_cost.toFixed(2)}`,
      40,
      y
    );
    y += 20;
  }

  // Day-wise Itinerary
  for (const day of plan.itinerary_plan.days) {
    if (y > 660) {
      doc.addPage();
      y = 48;
    }
    doc.setFontSize(12);
    doc.setTextColor(14, 116, 144);
    doc.text(`Day ${day.day_number} (${day.date}): ${day.theme}`, 40, y);
    doc.setTextColor(15, 23, 42);
    y += 8;

    const rows = [
      ...day.morning_activities.map((a) => ['Morning', a.title, `${a.duration_hours}h`, `${cur} ${a.estimated_cost.toFixed(2)}`]),
      ...day.afternoon_activities.map((a) => ['Afternoon', a.title, `${a.duration_hours}h`, `${cur} ${a.estimated_cost.toFixed(2)}`]),
      ...day.evening_activities.map((a) => ['Evening', a.title, `${a.duration_hours}h`, `${cur} ${a.estimated_cost.toFixed(2)}`]),
    ];

    autoTable(doc, {
      startY: y,
      head: [['Time', 'Activity', 'Duration', 'Est. Cost/pp']],
      body: rows,
      theme: 'grid',
      headStyles: { fillColor: [30, 41, 59] },
      margin: { left: 40, right: 40 },
    });
    y = (doc as unknown as { lastAutoTable: { finalY: number } }).lastAutoTable.finalY + 18;
  }

  const slug = plan.destination_plan.destination_name.toLowerCase().replace(/[^a-z0-9]+/g, '-');
  doc.save(`voyageai-${slug}-${plan.trip_id}.pdf`);
}
