<?php

namespace App\Http\Controllers;

use Illuminate\Http\Request;
use App\Models\Internship;
use App\Models\Application;

class InternshipController extends Controller
{
    // مهمة IOP-2: إنشاء فرصة تدريب جديدة
    public function store(Request $request)
    {
        $validated = $request->validate([
            'company_id' => 'required|exists:companies,id',
            'title' => 'required|string|max:255',
            'description' => 'required|string',
            'requirements' => 'required|string',
            'location' => 'required|string|max:255',
            'duration' => 'required|string|max:100',
        ]);

        $internship = Internship::create($validated);

        return response()->json([
            'status' => 'success',
            'message' => 'Internship opportunity created successfully!',
            'data' => $internship
        ], 201);
    }

    // مهمة IOP-5: تعديل بيانات فرصة تدريب منشورة
    public function update(Request $request, $id)
    {
        $internship = Internship::findOrFail($id);

        $validated = $request->validate([
            'title' => 'required|string|max:255',
            'description' => 'required|string',
            'requirements' => 'required|string',
            'location' => 'required|string|max:255',
            'duration' => 'required|string|max:100',
        ]);

        $internship->update($validated);

        return response()->json([
            'status' => 'success',
            'message' => 'Internship updated successfully!',
            'data' => $internship
        ], 200);
    }

    // مهمة IOP-6: عرض طلبات الطلاب المتقدمين على فرص الشركة
    public function viewApplications($companyId)
    {
        $applications = Application::with(['student', 'internship'])
            ->whereHas('internship', function ($query) use ($companyId) {
                $query->where('company_id', $companyId);
            })->get();

        return response()->json([
            'status' => 'success',
            'data' => $applications
        ], 200);
    }
}